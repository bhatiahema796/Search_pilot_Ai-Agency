import shutil
import tarfile
import urllib.request
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_URL = "https://archive.ics.uci.edu/static/public/332/online+news+popularity.zip"
ARCHIVE_PATH = ROOT / "online_news_popularity.zip"
RAW_DIR = ROOT / "data" / "external" / "raw"


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(ARCHIVE_URL, ARCHIVE_PATH)
    extract_dir = ROOT / "external_datasets_tmp"
    extract_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ARCHIVE_PATH) as archive:
        archive.extractall(extract_dir)

    source = extract_dir / "OnlineNewsPopularity" / "OnlineNewsPopularity.csv"
    destination = RAW_DIR / "OnlineNewsPopularity.csv"
    shutil.copy2(source, destination)
    print(destination)


if __name__ == "__main__":
    main()
