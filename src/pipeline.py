import logging
from pathlib import Path

import yaml

from src.public_website_data_pipeline import export_datasets
from src.public_website_model import train_and_save


ROOT = Path(__file__).resolve().parent.parent
logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger("searchpilot-pds")


def run_pipeline(config_path: Path = ROOT / "config" / "config.yaml"):
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    raw_path = ROOT / config["public_dataset"]["raw_path"]
    processed_path = ROOT / config["public_dataset"]["processed_path"]
    model_path = ROOT / config["model"]["output_path"]

    raw, processed, median_shares = export_datasets(raw_path, processed_path)
    model, data = train_and_save(processed_path, model_path)
    LOGGER.info(
        "Pipeline complete: raw_rows=%s processed_rows=%s median_shares=%s model=%s",
        len(raw),
        len(processed),
        median_shares,
        model_path,
    )
    return model, data


if __name__ == "__main__":
    run_pipeline()
