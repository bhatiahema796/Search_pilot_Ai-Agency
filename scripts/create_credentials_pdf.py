from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT = BASE_DIR / "docs" / "Credentials_and_Access.pdf"


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("SearchPilot AI - Credentials and Access", styles["Title"]),
        Spacer(1, 8 * mm),
        Paragraph("<b>Hosted HTTPS URL:</b> Pending deployment", styles["Normal"]),
        Paragraph("<b>Local URL:</b> http://localhost:8501", styles["Normal"]),
        Paragraph(
            "<b>GitHub:</b> https://github.com/bhatiahema796/Search_pilot_Ai-Agency",
            styles["Normal"],
        ),
        Paragraph("<b>Google Drive demo video:</b> Pending upload", styles["Normal"]),
        Spacer(1, 6 * mm),
        Paragraph("Test Accounts", styles["Heading2"]),
        Paragraph(
            "The application currently has a Boss login only. Employees are dashboard "
            "roles and do not have separate authentication accounts.",
            styles["Normal"],
        ),
        Paragraph("<b>Boss:</b> Test credentials are in the private submission .env.", styles["Normal"]),
        Spacer(1, 6 * mm),
        Paragraph("Environment Variables", styles["Heading2"]),
        Paragraph(
            "OPENROUTER_API_KEY, OPENROUTER_MODEL, BOSS_USERNAME, BOSS_PASSWORD, "
            "GMAIL_ADDRESS, GMAIL_APP_PASSWORD, GMAIL_TO, GOOGLE_SHEET_ID, "
            "GOOGLE_SERVICE_ACCOUNT_JSON, SEARCHPILOT_DB_PATH",
            styles["Normal"],
        ),
        Spacer(1, 6 * mm),
        Paragraph(
            "Do not place real API keys or passwords in this PDF or public repository. "
            "Include actual private test values only in the submission .env.",
            styles["Normal"],
        ),
    ]
    SimpleDocTemplate(str(OUTPUT), pagesize=A4).build(story)
    print(OUTPUT)


if __name__ == "__main__":
    main()
