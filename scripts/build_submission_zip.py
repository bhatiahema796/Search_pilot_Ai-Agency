import shutil
import zipfile
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT = BASE_DIR / "SearchPilotAI_submission.zip"
EXCLUDED_NAMES = {
    ".git",
    ".venv",
    "__pycache__",
    "logs",
    "reports",
    "data",
    "database",
}
EXCLUDED_SUFFIXES = {
    ".pyc",
}
EXCLUDED_FILES = {
    ".env",
    "google_service_account.json",
}


def should_exclude(path):
    relative = path.relative_to(BASE_DIR)
    if any(part in EXCLUDED_NAMES for part in relative.parts):
        return True
    if path.name in EXCLUDED_FILES:
        return relative.parts != ("submission", ".env")
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return True
    return False


def main():
    if OUTPUT.exists():
        OUTPUT.unlink()

    with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in BASE_DIR.rglob("*"):
            if not path.is_file() or should_exclude(path):
                continue
            archive.write(path, path.relative_to(BASE_DIR))

    print(OUTPUT)


if __name__ == "__main__":
    main()
