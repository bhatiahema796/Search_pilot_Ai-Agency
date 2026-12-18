from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "docs" / "SearchPilot_AI_Submission_Demo.pptx"
SCREENSHOTS = ROOT / "docs" / "screenshots"

NAVY = RGBColor(23, 25, 54)
PURPLE = RGBColor(91, 95, 239)
WHITE = RGBColor(255, 255, 255)
TEXT = RGBColor(34, 39, 58)
MUTED = RGBColor(105, 112, 134)
PALE = RGBColor(244, 245, 251)
GREEN = RGBColor(34, 139, 94)
ORANGE = RGBColor(210, 126, 34)


def textbox(slide, text, left, top, width, height, size=18, color=TEXT, bold=False):
    shape = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = shape.text_frame
    frame.word_wrap = True
    frame.clear()
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.font.size = Pt(size)
    paragraph.font.color.rgb = color
    paragraph.font.bold = bold
    return shape


def title(slide, heading, subtitle=None):
    textbox(slide, heading, 0.65, 0.35, 12.0, 0.55, 27, NAVY, True)
    if subtitle:
        textbox(slide, subtitle, 0.68, 0.92, 11.8, 0.38, 11, MUTED)


def bullets(slide, items, left=0.75, top=1.55, width=11.85, height=5.25, size=18):
    shape = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = shape.text_frame
    frame.word_wrap = True
    frame.clear()
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = item
        paragraph.font.size = Pt(size)
        paragraph.font.color.rgb = TEXT
        paragraph.space_after = Pt(10)


def footer(slide, number):
    textbox(slide, "SearchPilot AI | Submission Demo", 0.68, 7.12, 8.5, 0.22, 8, MUTED)
    textbox(slide, str(number), 12.15, 7.12, 0.35, 0.22, 8, MUTED, True)


def image(slide, filename, left, top, width, height):
    path = SCREENSHOTS / filename
    if path.exists():
        slide.shapes.add_picture(str(path), Inches(left), Inches(top), Inches(width), Inches(height))
    else:
        textbox(slide, f"[Screenshot needed: {filename}]", left, top, width, height, 14, ORANGE, True)


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

slide = prs.slides.add_slide(prs.slide_layouts[6])
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = NAVY
textbox(slide, "SearchPilot AI", 0.85, 1.35, 11.5, 0.8, 38, WHITE, True)
textbox(slide, "Submission Demo: Autonomous SEO & AEO Agency", 0.88, 2.25, 11.4, 0.7, 25, WHITE)
textbox(slide, "Working dashboard • live task ledger • AI employee workflow", 0.90, 3.15, 11.2, 0.45, 16, RGBColor(199, 210, 254))
textbox(slide, "Current status: local demo complete; public HTTPS link pending", 0.90, 5.65, 11.5, 0.5, 14, RGBColor(255, 208, 120))

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "1. Submission requirements", "What this presentation demonstrates")
bullets(slide, [
    "A live, functional demo using real dashboard data and configured integrations.",
    "Local run instructions and, when available, a public HTTPS deployment.",
    "Sample inputs for website, client registration, and Boss task assignment.",
    "Credentials/access information supplied privately in the submission package.",
    "GitHub repository information and private credentials/access information.",
], size=20)
footer(slide, 2)

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "2. Working demo status", "Be explicit about completed and pending items")
bullets(slide, [
    "Completed: Streamlit dashboard, SQLite-backed projects/tasks, task assignment, status board, reports, and chat.",
    "Completed: local website crawl and Google Sheets task logging when credentials are configured.",
    "Completed: sample inputs and credentials/access PDF template.",
    "Pending: public HTTPS URL and confirmed hosted deployment.",
    "Caution: the app has a single Boss login; employee roles do not have separate accounts.",
], size=17)
footer(slide, 3)

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "3. System overview", "One coordinated agency with eight named roles")
bullets(slide, [
    "Project Manager coordinates projects and tasks.",
    "Six specialists: keyword, content, technical SEO, AEO, competitor, and performance.",
    "Quality Auditor independently reviews specialist outputs.",
    "Streamlit UI → SQLite → employee runner → integrations.",
    "OpenRouter supplies AI execution; results are not fake/hard-coded.",
], size=19)
footer(slide, 4)

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "4. Architecture and data flow", "Assignment to audit output")
bullets(slide, [
    "Boss registers a client or assigns a task.",
    "The dashboard creates a project/task in SQLite.",
    "Task data is synchronized to the Google Sheets ledger.",
    "The worker runs employee instructions and calls the configured AI API.",
    "Status, output, or failure is written back to SQLite and Sheets.",
    "The Quality Auditor can request revision or approve work.",
], size=18)
footer(slide, 5)

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "5. Local setup", "Run the submitted ZIP locally")
bullets(slide, [
    "Unzip the submission.",
    "Create/activate a Python virtual environment.",
    "Install: pip install -r requirements.txt",
    "Copy submission/.env values to project .env and fill the private test values.",
    "Initialize Google Sheets headers if needed.",
    "Run: python -m streamlit run dashboard/app.py",
    "Open: http://localhost:8501",
], size=18)
footer(slide, 6)

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "6. Sample inputs", "Use the supplied reference files")
bullets(slide, [
    "Website: sample_inputs/rocketbean.txt",
    "Client registration values: sample_inputs/client_registration.json",
    "Boss task title/description/employee/priority: sample_inputs/boss_task.json",
    "Current limitation: the app does not automatically import these files; copy values into dashboard fields.",
    "For an easier submission, add file-upload/import controls in a future release.",
], size=18)
footer(slide, 7)

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "7. Dashboard walkthrough", "Screenshots should match the live demo")
image(slide, "dashboard-overview.png", 0.45, 1.45, 6.05, 5.2)
image(slide, "task-board.png", 6.75, 1.45, 6.05, 5.2)
footer(slide, 8)

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "8. Task assignment and execution", "Expected on-screen sequence")
bullets(slide, [
    "Login as Boss.",
    "Open Client registration or Assign task.",
    "Enter project/site/task details.",
    "Submit and confirm the success/project-task ID.",
    "Open Live task board and filter employee/status.",
    "Show In Progress, Submitted/Under Review, revision, and completion states.",
    "Open Reports for task summary and CSV export.",
], size=18)
footer(slide, 9)

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "9. Google Sheets and email", "Live integrations")
image(slide, "google-sheet-ledger.png", 0.45, 1.45, 6.05, 2.35)
image(slide, "email-evidence.png", 6.75, 1.45, 6.05, 2.35)
bullets(slide, [
    "Sheets ledger: task ID, timestamp, assignee, employee, description, priority, status, result, completion time, deadline.",
    "Email report: scheduled or manual; depends on Gmail and configured secrets.",
], left=0.75, top=4.15, width=11.85, height=2.35, size=15)
footer(slide, 10)

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "10. Credentials and access", "Private submission information")
bullets(slide, [
    "Hosted HTTPS URL: pending deployment.",
    "Local URL: http://localhost:8501.",
    "GitHub: https://github.com/bhatiahema796/Search_pilot_Ai-Agency",
    "Boss test account: supplied privately in .env.",
    "Other roles: no separate login; accessible under one Boss session.",
    "Never expose API keys, app passwords, or service-account JSON publicly.",
], size=18)
footer(slide, 11)

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "11. Honest limitation and risk log", "Do not overstate the submission")
bullets(slide, [
    "No live public HTTPS URL is currently confirmed.",
    "OpenRouter is an external API/model service, not a bundled trained model file.",
    "AI failures and quality-review failures can block final report delivery.",
    "The full final report should not be described as generated unless run evidence confirms it.",
    "Real credentials in the original .env/chat context must be rotated.",
    "A public submission must use deployment secrets, not committed credentials.",
], size=18)
footer(slide, 12)

slide = prs.slides.add_slide(prs.slide_layouts[6])
title(slide, "12. Submission close-out checklist", "Before final delivery")
bullets(slide, [
    "Deploy and test the public HTTPS URL.",
    "Generate/refresh Credentials_and_Access.pdf with real private test values.",
    "Verify all sample inputs.",
    "Test the ZIP on a clean machine.",
    "Update README with exact URLs and run steps.",
    "Rebuild the ZIP and verify root .env is excluded.",
], size=19)
footer(slide, 13)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUTPUT)
print(OUTPUT)
