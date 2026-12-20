import sqlite3
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "searchpilot.db"


def load_searchpilot_tasks(db_path: Path = DB_PATH) -> pd.DataFrame:
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    tasks = pd.read_sql_query(
        """
        SELECT t.*, p.status AS project_status, p.category, p.country,
               p.services, p.seo_goals
        FROM tasks t
        JOIN projects p ON p.project_id = t.project_id
        """,
        connection,
    )
    connection.close()
    tasks["target_completed"] = (tasks["status"] == "Completed").astype(int)
    return tasks


def build_model_features(tasks: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    created = pd.to_datetime(tasks["created_at"], utc=True, errors="coerce")
    features = pd.DataFrame({
        "employee": tasks["employee"].fillna("Unknown").astype(str),
        "priority": tasks["priority"].fillna("Medium").astype(str),
        "assigned_by": tasks["assigned_by"].fillna("Unknown").astype(str),
        "project_status": tasks["project_status"].fillna("Unknown").astype(str),
        "category": tasks["category"].fillna("Unknown").astype(str),
        "country": tasks["country"].fillna("Unknown").astype(str),
        "has_services": tasks["services"].notna().astype(int),
        "has_goals": tasks["seo_goals"].notna().astype(int),
        "title_length": tasks["title"].fillna("").str.len(),
        "description_length": tasks["description"].fillna("").str.len(),
        "input_length": tasks["input_data"].fillna("").str.len(),
        "has_deadline": tasks["deadline"].notna().astype(int),
        "created_hour": created.dt.hour.fillna(-1),
        "created_weekday": created.dt.weekday.fillna(-1),
    })
    return features, tasks["target_completed"].astype(int)


def export_datasets(raw_path: Path, processed_path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    tasks = load_searchpilot_tasks()
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    processed_path.parent.mkdir(parents=True, exist_ok=True)
    tasks.to_csv(raw_path, index=False)
    features, target = build_model_features(tasks)
    processed = features.copy()
    processed["target_completed"] = target
    processed.to_csv(processed_path, index=False)
    return tasks, processed
