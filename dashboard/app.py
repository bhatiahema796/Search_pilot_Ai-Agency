import json
import os
import sqlite3
import sys
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import streamlit as st
import joblib
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
sys.path.insert(0, str(BASE_DIR))

load_dotenv(BASE_DIR / ".env")

for secret_name in (
    "BOSS_USERNAME",
    "BOSS_PASSWORD",
    "GOOGLE_SHEET_ID",
    "GOOGLE_SERVICE_ACCOUNT_JSON",
    "GMAIL_ADDRESS",
    "GMAIL_APP_PASSWORD",
    "GMAIL_TO",
    "OPENROUTER_API_KEY",
    "OPENROUTER_MODEL",
    "PDS_ADMIN_USERNAME",
    "PDS_ADMIN_PASSWORD",
    "PDS_USER_USERNAME",
    "PDS_USER_PASSWORD",
    "PDS_SESSION_TIMEOUT_MINUTES",
):
    if secret_name not in os.environ:
        try:
            secret_value = st.secrets.get(secret_name)
        except (KeyError, FileNotFoundError):
            secret_value = None
        if secret_value:
            os.environ[secret_name] = str(secret_value)

from database.db import DB_PATH, initialize_database, get_db
from shared.project_service import create_project, get_project
from shared.project_runner import run_project
from shared.ai_engine import ask_ai
from integrations.google_sheets import log_task
from shared.boss_task_runner import start_boss_task
from shared.pds_auth import authenticate, audit, ensure_test_users

st.set_page_config(
    page_title="SearchPilot AI - Boss Command Center",
    page_icon=":material/rocket_launch:",
    layout="wide",
)

initialize_database()
ensure_test_users()

if "auth" not in st.session_state:
    st.session_state.auth = None
if "auth_time" not in st.session_state:
    st.session_state.auth_time = None

timeout_minutes = int(os.getenv("PDS_SESSION_TIMEOUT_MINUTES", "30"))
if st.session_state.auth_time:
    elapsed = (datetime.now(timezone.utc) - st.session_state.auth_time).total_seconds() / 60
    if elapsed >= timeout_minutes:
        st.session_state.auth = None
        st.session_state.auth_time = None

if st.session_state.auth is None:
    st.title("SearchPilot AI sign in")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Sign in", type="primary", width="stretch"):
        authenticated = authenticate(username, password)
        if authenticated:
            st.session_state.auth = authenticated
            st.session_state.auth_time = datetime.now(timezone.utc)
            audit(authenticated["username"], "login", "Successful login")
            st.rerun()
        else:
            audit(username or "unknown", "login_failed", "Invalid credentials")
            st.error("Invalid username or password.")
    st.stop()

current_role = st.session_state.auth["role"]

EMPLOYEES = [
    ("Project Manager", "project-manager", ":material/manage_accounts:", "Coordinates the agency"),
    ("Keyword Researcher", "keyword-researcher", ":material/search:", "SEO keyword research"),
    ("SEO Content Writer", "seo-content-writer", ":material/edit_note:", "SEO content creation"),
    ("Technical SEO Auditor", "technical-seo-auditor", ":material/build:", "Technical SEO audits"),
    ("AEO Specialist", "aeo-specialist", ":material/psychology:", "Answer engine optimization"),
    ("Competitor Analyst", "competitor-analyst", ":material/monitoring:", "Competitor analysis"),
    ("Performance Analyst", "performance-analyst", ":material/analytics:", "Performance reporting"),
    ("Quality Auditor", "quality-auditor", ":material/verified:", "Quality verification"),
]
EMPLOYEE_MAP = {name: slug for name, slug, _, _ in EMPLOYEES}
EMPLOYEE_SLUG_MAP = {slug: name for name, slug, _, _ in EMPLOYEES}


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.row_factory = sqlite3.Row
    return connection


def fetch_all(query, params=()):
    with get_connection() as connection:
        return [dict(row) for row in connection.execute(query, params).fetchall()]


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def normalize_status(status):
    status = str(status or "Queued")
    return {
        "Pending": "Queued",
        "Assigned": "Queued",
        "In Progress": "In Progress",
        "Under Review": "In Progress",
        "Submitted for Review": "In Progress",
        "Needs Revision": "Blocked",
        "Rejected": "Blocked",
        "Failed": "Blocked",
        "Completed": "Completed",
    }.get(status, status if status in ("Queued", "In Progress", "Blocked", "Completed") else "Queued")


def load_data():
    projects = fetch_all("""
        SELECT p.*, c.company_name, c.email
        FROM projects p
        JOIN clients c ON c.id = p.client_id
        ORDER BY p.created_at DESC
    """)
    tasks = fetch_all("SELECT * FROM tasks ORDER BY created_at DESC")
    logs = fetch_all("SELECT * FROM activity_logs ORDER BY timestamp DESC")
    reports = fetch_all("SELECT * FROM reports ORDER BY created_at DESC")
    emails = fetch_all("SELECT * FROM email_deliveries ORDER BY created_at DESC")
    evidence = fetch_all("SELECT * FROM website_evidence ORDER BY collected_at DESC")
    return projects, tasks, logs, reports, emails, evidence


@st.cache_data(ttl=10)
def load_cached_data():
    return load_data()


projects, tasks, logs, reports, emails, evidence = load_cached_data()


def add_chat(employee, role, message):
    with get_db() as db:
        db.execute(
            "INSERT INTO chat_history (employee, role, message, created_at) VALUES (?, ?, ?, ?)",
            (employee, role, message, now_iso()),
        )


def get_chat(employee):
    with get_db() as db:
        rows = db.execute(
            "SELECT role, message, created_at FROM chat_history WHERE employee = ? ORDER BY id",
            (employee,),
        ).fetchall()
    return [dict(row) for row in rows]


def ledger_task(task_id, assigned_by, employee, description, priority, status, deadline="", result_link="", completion_time=""):
    try:
        log_task(task_id, now_iso(), assigned_by, employee, description, priority, normalize_status(status), result_link, completion_time, deadline)
    except Exception as error:
        st.warning(f"Google Sheet ledger is unavailable: {error}")


def create_boss_task(project_id, title, description, employee, priority, deadline):
    task_id = "TASK-" + uuid.uuid4().hex[:10].upper()
    timestamp = now_iso()
    with get_db() as db:
        db.execute(
            """
            INSERT INTO tasks (
                task_id, project_id, employee, description, title, priority, deadline,
                assigned_by, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Queued', ?)
            """,
            (task_id, project_id, employee, description, title, priority, deadline, "Boss", timestamp),
        )
        db.execute(
            """
            INSERT INTO activity_logs (project_id, agent_name, task_performed, output_status, timestamp)
            VALUES (?, ?, ?, 'Queued', ?)
            """,
            (project_id, employee, title, timestamp),
        )
    ledger_task(task_id, "Boss", employee, f"{title}: {description}", priority, "Queued", deadline)
    st.cache_data.clear()
    start_boss_task(task_id)
    return task_id


def update_task_status(task_id, status, output="", error="", result_link=""):
    timestamp = now_iso()
    normalized = normalize_status(status)
    with get_db() as db:
        db.execute(
            """
            UPDATE tasks SET status = ?, output = COALESCE(NULLIF(?, ''), output),
            error = NULLIF(?, ''), result_link = NULLIF(?, ''),
            started_at = COALESCE(started_at, ?),
            completed_at = CASE WHEN ? = 'Completed' THEN ? ELSE completed_at END,
            completion_time = CASE WHEN ? = 'Completed' THEN ? ELSE completion_time END
            WHERE task_id = ?
            """,
            (normalized, output, error, result_link, timestamp, normalized, timestamp,
             normalized, timestamp, task_id),
        )
        task = db.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
        if task:
            db.execute(
                "INSERT INTO activity_logs (project_id, agent_name, task_performed, output_status, timestamp) VALUES (?, ?, ?, ?, ?)",
                (task["project_id"], task["employee"], task["title"] or task["description"], normalized, timestamp),
            )
    if task:
        ledger_task(
            task_id,
            task["assigned_by"] or "Boss",
            task["employee"],
            task["title"] or task["description"],
            task["priority"] or "Medium",
            normalized,
            task["deadline"] or "",
            result_link,
            timestamp if normalized == "Completed" else "",
        )
    st.cache_data.clear()


def pm_answer(prompt):
    _, task_rows, _, _, _, _ = load_data()
    prompt_lower = prompt.lower()

    running = [t for t in task_rows if normalize_status(t["status"]) == "In Progress"]
    queued = [t for t in task_rows if normalize_status(t["status"]) == "Queued"]
    blocked = [t for t in task_rows if normalize_status(t["status"]) == "Blocked"]
    completed = [t for t in task_rows if normalize_status(t["status"]) == "Completed"]

    if "running" in prompt_lower or "projects/tasks" in prompt_lower:
        return f"There are currently **{len(running)} tasks in progress** and **{len(queued)} queued** across the agency."

    if "blocked" in prompt_lower:
        if not blocked:
            return "There are currently no blocked tasks."
        lines = [f"- **{t['task_id']}** | {EMPLOYEE_SLUG_MAP.get(t['employee'], t['employee'])}: {t['title'] or t['description']}. Reason: {t['error'] or 'No block reason recorded.'}" for t in blocked]
        return "Blocked tasks:\n" + "\n".join(lines)

    if "sales" in prompt_lower or "lead" in prompt_lower:
        return "This SearchPilot AI agency does not have a Sales or Outbound employee. The agency reports SEO/AEO performance instead of lead-generation records."

    if "post" in prompt_lower or "published" in prompt_lower:
        today = datetime.now(timezone.utc).date().isoformat()
        post_tasks = [t for t in task_rows if t["employee"] == "seo-content-writer" and (t["completed_at"] or "").startswith(today)]
        if not post_tasks:
            return "0 posts are recorded as published today. No publication platform is recorded in the ledger."
        return f"{len(post_tasks)} content task(s) completed today. Platforms: not recorded."

    if "completed" in prompt_lower and ("week" in prompt_lower or "most" in prompt_lower):
        since = datetime.now(timezone.utc) - timedelta(days=7)
        counts = {}
        for task in completed:
            stamp = task["completed_at"] or task["completed_at"] or ""
            try:
                parsed = datetime.fromisoformat(stamp)
            except Exception:
                continue
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            if parsed >= since:
                counts[task["employee"]] = counts.get(task["employee"], 0) + 1
        if not counts:
            return "No employee completed a task in the last 7 days."
        employee = max(counts, key=counts.get)
        return f"**{EMPLOYEE_SLUG_MAP.get(employee, employee)}** completed the most tasks this week: {counts[employee]}."

    if "status" in prompt_lower or "summary" in prompt_lower:
        return f"Agency status: {len(completed)} completed, {len(running)} in progress, {len(queued)} queued, and {len(blocked)} blocked tasks."

    return "I can answer from the live ledger. Ask for running tasks, blocked tasks, completed work this week, sales/lead status, or today's published posts."


with st.sidebar:
    st.markdown("### SearchPilot AI")
    st.caption(f"{current_role} workspace")
    admin_pages = [
        "Overview",
        "Assign task",
        "Live task board",
        "Reports",
        "Project Manager chat",
        "Employee chat",
        "Employee overview",
        "Client registration",
        "ML dashboard",
    ]
    analyst_pages = [
        "Overview",
        "Live task board",
        "Reports",
        "Employee overview",
        "ML dashboard",
    ]
    page = st.radio(
        "Workspace",
        admin_pages if current_role == "Admin" else analyst_pages,
        label_visibility="collapsed",
    )
    st.markdown("---")
    if st.button("Sign out", width="stretch"):
        audit(st.session_state.auth["username"], "logout", "User signed out")
        st.session_state.auth = None
        st.session_state.auth_time = None
        st.rerun()

allowed_pages = admin_pages if current_role == "Admin" else analyst_pages
if page not in allowed_pages:
    audit(st.session_state.auth["username"], "access_denied", f"Attempted page: {page}")
    st.error("You do not have permission to open this page.")
    st.stop()

if not projects and page != "Client registration":
    st.info("Register the first client before using agency operations.")
    page = "Client registration"


if page == "Overview":
    st.title("Agency overview")
    running = sum(normalize_status(t["status"]) == "In Progress" for t in tasks)
    completed = sum(normalize_status(t["status"]) == "Completed" for t in tasks)
    blocked = sum(normalize_status(t["status"]) == "Blocked" for t in tasks)
    with st.container(horizontal=True):
        st.metric("Employees", 8, border=True)
        st.metric("Active projects", sum(p["status"] not in ("Quality Approved",) for p in projects), border=True)
        st.metric("Running tasks", running, border=True)
        st.metric("Completed tasks", completed, border=True)
        st.metric("Blocked tasks", blocked, border=True)

    c1, c2 = st.columns([2, 1])
    with c1:
        st.subheader("Task status")
        status_counts = pd.Series([normalize_status(t["status"]) for t in tasks]).value_counts()
        if not status_counts.empty:
            st.bar_chart(status_counts, alt="Task counts by status")
    with c2:
        st.subheader("Latest activity")
        show_logs = [{
            "Employee": EMPLOYEE_SLUG_MAP.get(x["agent_name"], x["agent_name"]),
            "Status": x["output_status"],
            "Time": x["timestamp"],
        } for x in logs[:8]]
        st.dataframe(pd.DataFrame(show_logs), hide_index=True, alt="Recent agency activity")


elif page == "Client registration":
    st.title("Client registration")
    with st.form("client_registration"):
        c1, c2 = st.columns(2)
        with c1:
            company = st.text_input("Company name")
            email = st.text_input("Email")
            website = st.text_input("Website", placeholder="https://example.com")
        with c2:
            category = st.text_input("Business category")
            country = st.text_input("Country")
            audience = st.text_area("Target audience")
        services = st.text_area("Services")
        goals = st.text_area("SEO and AEO goals")
        competitors = st.text_area("Competitor websites")
        submitted = st.form_submit_button("Register client", type="primary")
    if submitted:
        if not company or not website.startswith(("http://", "https://")):
            st.error("A company name and valid website URL are required.")
        else:
            result = create_project(company, website, email, category, country, audience, services, goals, competitors)
            st.success(f"Project created: {result['project_id']}")
            st.cache_data.clear()
            st.rerun()


elif page == "Assign task":
    st.title("Assign a task")
    project_options = {f'{p["company_name"]} | {p["project_id"]}': p["project_id"] for p in projects}
    project_label = st.selectbox("Client project", list(project_options))
    project_id = project_options[project_label]
    with st.form("assign_task"):
        title = st.text_input("Task title")
        description = st.text_area("Task description")
        c1, c2, c3 = st.columns(3)
        with c1:
            employee_label = st.selectbox("Assigned employee", [name for name, *_ in EMPLOYEES])
        with c2:
            priority = st.selectbox("Priority", ["Low", "Medium", "High", "Critical"])
        with c3:
            deadline = st.date_input("Deadline", value=date.today() + timedelta(days=1))
        submitted = st.form_submit_button("Assign task", type="primary")
    if submitted:
        if not title or not description:
            st.error("Task title and description are required.")
        else:
            task_id = create_boss_task(project_id, title, description, EMPLOYEE_MAP[employee_label], priority, deadline.isoformat())
            st.success(f"Task {task_id} assigned to {employee_label}.")


elif page == "Live task board":
    st.title("Live task board")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        employee_filter = st.selectbox("Employee", ["All"] + [name for name, *_ in EMPLOYEES])
    with c2:
        status_filter = st.selectbox("Status", ["All", "Queued", "In Progress", "Blocked", "Completed"])
    with c3:
        priority_filter = st.selectbox("Priority", ["All", "Low", "Medium", "High", "Critical"])
    with c4:
        date_filter = st.date_input("Deadline on or after", value=None)

    filtered = []
    for task in tasks:
        employee_name = EMPLOYEE_SLUG_MAP.get(task["employee"], task["employee"])
        if employee_filter != "All" and employee_name != employee_filter:
            continue
        if status_filter != "All" and normalize_status(task["status"]) != status_filter:
            continue
        if priority_filter != "All" and (task["priority"] or "Medium") != priority_filter:
            continue
        if date_filter and task["deadline"] and str(task["deadline"]) < date_filter.isoformat():
            continue
        filtered.append(task)

    rows = [{
        "Task ID": t["task_id"],
        "Employee": EMPLOYEE_SLUG_MAP.get(t["employee"], t["employee"]),
        "Title": t["title"] or t["description"],
        "Priority": t["priority"] or "Medium",
        "Status": normalize_status(t["status"]),
        "Deadline": t["deadline"] or "",
        "Created": t["created_at"],
    } for t in filtered]
    st.dataframe(pd.DataFrame(rows), hide_index=True, alt="Live agency task board")

    for task in filtered:
        with st.expander(f'{task["task_id"]} | {task["title"] or task["description"]}'):
            st.write("**Assigned by:**", task["assigned_by"] or "Project Manager")
            st.write("**Description:**", task["description"])
            st.write("**Status:**", normalize_status(task["status"]))
            st.write("**Output:**", task["output"] or "No output recorded")
            st.write("**Error / block reason:**", task["error"] or "None")
            b1, b2, b3 = st.columns(3)
            if b1.button("Start", key=f"start_{task['task_id']}"):
                update_task_status(task["task_id"], "In Progress")
                st.rerun()
            if b2.button("Complete", key=f"complete_{task['task_id']}"):
                update_task_status(task["task_id"], "Completed", output=task["output"] or "Task completed in the Boss Command Center.")
                st.rerun()
            if b3.button("Block", key=f"block_{task['task_id']}"):
                update_task_status(task["task_id"], "Blocked", error="Waiting for clarification or external input.")
                st.rerun()


elif page == "Reports":
    st.title("Agency reports")
    today = datetime.now(timezone.utc).date()
    week = today - timedelta(days=7)
    completed_week = []
    for task in tasks:
        if normalize_status(task["status"]) != "Completed":
            continue
        stamp = task["completed_at"] or task["completed_at"] or task["created_at"]
        try:
            if datetime.fromisoformat(stamp).date() >= week:
                completed_week.append(task)
        except Exception:
            pass

    with st.container(horizontal=True):
        st.metric("Tasks today", sum((t["created_at"] or "").startswith(today.isoformat()) for t in tasks), border=True)
        st.metric("Completed this week", len(completed_week), border=True)
        st.metric("Blocked", sum(normalize_status(t["status"]) == "Blocked" for t in tasks), border=True)
        st.metric("Published posts today", 0, border=True)

    report_rows = []
    for name, slug, _, role in EMPLOYEES:
        employee_tasks = [t for t in tasks if t["employee"] == slug]
        completed_count = sum(normalize_status(t["status"]) == "Completed" for t in employee_tasks)
        pending_count = sum(normalize_status(t["status"]) in ("Queued", "In Progress", "Blocked") for t in employee_tasks)
        durations = []
        for t in employee_tasks:
            if t["created_at"] and t["completed_at"]:
                try:
                    durations.append((datetime.fromisoformat(t["completed_at"]) - datetime.fromisoformat(t["created_at"])).total_seconds() / 3600)
                except Exception:
                    pass
        report_rows.append({
            "Employee": name,
            "Role": role,
            "Completed": completed_count,
            "Pending": pending_count,
            "Average hours": round(sum(durations) / len(durations), 2) if durations else 0,
        })
    st.subheader("Per-employee report")
    report_df = pd.DataFrame(report_rows)
    st.dataframe(report_df, hide_index=True, alt="Employee performance report")

    csv_data = report_df.to_csv(index=False).encode("utf-8")
    st.download_button("Download report CSV", csv_data, "searchpilot_agency_report.csv", "text/csv", width="stretch")


elif page == "Project Manager chat":
    st.title("Chat with the Project Manager")
    key = "project-manager"
    for message in get_chat(key):
        with st.chat_message(message["role"], avatar=":material/smart_toy:" if message["role"] == "assistant" else None):
            st.write(message["message"])
    prompt = st.chat_input("Ask about live agency work")
    if prompt:
        with st.chat_message("user"):
            st.write(prompt)
        add_chat(key, "user", prompt)

        if "assign" in prompt.lower():
            import re
            match = re.search(r"to\s+(Project Manager|Keyword Researcher|SEO Content Writer|Technical SEO Auditor|AEO Specialist|Competitor Analyst|Performance Analyst|Quality Auditor)\s*:\s*(.+)", prompt, re.I)
            if match:
                employee_label = next((n for n in EMPLOYEE_MAP if n.lower() == match.group(1).lower()), None)
                if employee_label and projects:
                    description = match.group(2).strip()
                    deadline = (date.today() + timedelta(days=1)).isoformat()
                    task_id = create_boss_task(projects[0]["project_id"], description[:80], description, EMPLOYEE_MAP[employee_label], "Medium", deadline)
                    response = f"Task **{task_id}** created and assigned to {employee_label}, due tomorrow."
                else:
                    response = "I could not identify an employee or there is no active client project."
            else:
                response = "To assign work, use: `Assign to SEO Content Writer: create 3 LinkedIn posts about our new service, due tomorrow.`"
        else:
            response = pm_answer(prompt)
        with st.chat_message("assistant", avatar=":material/smart_toy:"):
            st.write(response)
        add_chat(key, "assistant", response)


elif page == "Employee chat":
    st.title("Chat with an employee")
    employee_label = st.selectbox("Employee", [name for name, *_ in EMPLOYEES])
    employee_slug = EMPLOYEE_MAP[employee_label]
    for message in get_chat(employee_slug):
        with st.chat_message(message["role"], avatar=":material/person:" if message["role"] == "assistant" else None):
            st.write(message["message"])
    prompt = st.chat_input(f"Message {employee_label}")
    if prompt:
        add_chat(employee_slug, "user", prompt)
        employee_tasks = [t for t in tasks if t["employee"] == employee_slug]
        active = [t for t in employee_tasks if normalize_status(t["status"]) in ("Queued", "In Progress", "Blocked")]
        if active:
            response = f"I currently have {len(active)} open task(s). Latest task: **{active[0]['title'] or active[0]['description']}**."
        else:
            response = "I have no open tasks. I am currently idle and ready for a new assignment."
        add_chat(employee_slug, "assistant", response)
        st.rerun()


elif page == "ML dashboard":
    st.title("SearchPilot task completion model")
    st.caption("Trained from existing SearchPilot SQLite task/project records")

    model_path = BASE_DIR / "models" / "searchpilot_task_completion.joblib"
    data_path = BASE_DIR / "data" / "processed" / "searchpilot_tasks_processed.csv"

    if not model_path.exists() or not data_path.exists():
        st.error("ML artifacts are missing. Run python scripts/train_searchpilot_task_model.py.")
    else:
        ml_role = st.segmented_control(
            "Dashboard",
            ["User / Analyst", "Admin"],
            default="User / Analyst",
        )
        ml_data = pd.read_csv(data_path)
        feature_names = [column for column in ml_data.columns if column != "target_completed"]
        categorical = ["employee", "priority", "assigned_by", "project_status", "category", "country"]

        if ml_role == "Admin":
            st.subheader("Model and dataset administration")
            c1, c2, c3 = st.columns(3)
            c1.metric("Training rows", len(ml_data))
            c2.metric("Features", len(feature_names))
            c3.metric("Completed labels", int(ml_data["target_completed"].sum()))
            st.warning("Demonstration model from 79 records; not reliable for production decisions.")
            st.dataframe(ml_data.head(20), hide_index=True)
            st.download_button(
                "Download processed dataset",
                ml_data.to_csv(index=False).encode("utf-8"),
                "searchpilot_tasks_processed.csv",
                "text/csv",
                width="stretch",
            )
        else:
            st.subheader("Prediction")
            selected = {}
            for name in categorical:
                selected[name] = st.text_input(
                    name,
                    value=ml_data[name].mode().iloc[0],
                    key=f"agency_sp_ml_{name}",
                )
            for index, name in enumerate([item for item in feature_names if item not in categorical]):
                selected[name] = st.number_input(
                    name,
                    value=float(ml_data[name].median()),
                    key=f"agency_sp_ml_feature_{index}",
                )

            if st.button("Predict", type="primary", width="stretch"):
                model = joblib.load(model_path)
                frame = pd.DataFrame([selected])
                prediction = int(model.predict(frame)[0])
                probability = float(model.predict_proba(frame)[0][prediction])
                label = "Likely completed" if prediction == 1 else "Likely not completed"
                st.success(f"Prediction: {label} ({probability:.1%} model probability)")
                st.caption("Small-data demonstration; do not use for employee or client decisions.")

            st.subheader("Dataset overview")
            st.dataframe(ml_data.describe().T, width="stretch")


elif page == "Employee overview":
    st.title("AI employee overview")
    cols = st.columns(2)
    for index, (name, slug, icon, role) in enumerate(EMPLOYEES):
        employee_tasks = [t for t in tasks if t["employee"] == slug]
        open_tasks = [t for t in employee_tasks if normalize_status(t["status"]) in ("Queued", "In Progress", "Blocked")]
        active = bool(open_tasks)
        today = datetime.now(timezone.utc).date().isoformat()
        today_output = sum((t["completed_at"] or "").startswith(today) for t in employee_tasks)
        with cols[index % 2]:
            with st.container(border=True):
                st.markdown(f"{icon} **{name}**")
                st.caption(role)
                st.write("Status:", ":green[Active]" if active else "Idle")
                st.write("Current task:", open_tasks[0]["title"] or open_tasks[0]["description"] if open_tasks else "No active task")
                st.metric("Today's output", today_output)
