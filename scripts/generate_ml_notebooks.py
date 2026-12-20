from pathlib import Path

import nbformat
from nbconvert import HTMLExporter
from nbconvert.preprocessors import ExecutePreprocessor


ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = ROOT / "notebooks"
NOTEBOOKS.mkdir(parents=True, exist_ok=True)


def notebook(cells):
    book = nbformat.v4.new_notebook()
    book["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "searchpilot-ml",
        },
        "language_info": {"name": "python", "version": "3"},
    }
    book["cells"] = [
        nbformat.v4.new_markdown_cell(cell)
        if isinstance(cell, str) and "\n" not in cell and cell.startswith("# ")
        else nbformat.v4.new_code_cell(cell)
        for cell in cells
    ]
    return book


def write(name, cells):
    path = NOTEBOOKS / name
    book = notebook(cells)
    nbformat.write(book, path)
    executed = nbformat.read(path, as_version=4)
    ExecutePreprocessor(timeout=120, kernel_name="searchpilot-ml").preprocess(executed, {"metadata": {"path": str(ROOT)}})
    nbformat.write(executed, path)
    html_exporter = HTMLExporter()
    html_exporter.exclude_input_prompt = True
    body, _ = html_exporter.from_notebook_node(executed)
    (NOTEBOOKS / (path.stem + ".html")).write_text(body, encoding="utf-8")


write("01_data_loading.ipynb", [
    "# 01 - Real dataset loading",
    "import sys\nfrom pathlib import Path\nroot = Path.cwd()\nif not (root / 'src').exists():\n    root = root.parent\nsys.path.insert(0, str(root))\nfrom src.data_pipeline import load_source_dataset\nframe = load_source_dataset()\nframe.shape",
    "frame.head()",
])

write("02_data_cleaning.ipynb", [
    "# 02 - Data cleaning",
    "import sys\nfrom pathlib import Path\nroot = Path.cwd()\nif not (root / 'src').exists():\n    root = root.parent\nsys.path.insert(0, str(root))\nfrom src.data_pipeline import load_source_dataset, clean_and_split_features\nframe = load_source_dataset()\nfeatures, target = clean_and_split_features(frame)\nprint(frame.shape, features.shape, target.value_counts().to_dict())",
    "features.isna().sum().sum(), features.duplicated().sum()",
])

write("03_exploratory_analysis.ipynb", [
    "# 03 - Exploratory analysis",
    "import sys\nfrom pathlib import Path\nroot = Path.cwd()\nif not (root / 'src').exists():\n    root = root.parent\nsys.path.insert(0, str(root))\nfrom src.data_pipeline import load_source_dataset\nimport pandas as pd\nframe = load_source_dataset()\nframe.describe().T.head(10)",
    "frame['target'].value_counts().rename(index={0:'malignant',1:'benign'})",
])

write("04_feature_engineering.ipynb", [
    "# 04 - Feature engineering",
    "import sys\nfrom pathlib import Path\nroot = Path.cwd()\nif not (root / 'src').exists():\n    root = root.parent\nsys.path.insert(0, str(root))\nfrom src.data_pipeline import load_source_dataset, clean_and_split_features\nfrom sklearn.preprocessing import StandardScaler\nframe = load_source_dataset()\nfeatures, target = clean_and_split_features(frame)\nscaled = StandardScaler().fit_transform(features)\nscaled.shape, scaled.mean(axis=0).round(2).sum()",
])

write("05_model_training_evaluation.ipynb", [
    "# 05 - Training and evaluation",
    "import sys\nfrom pathlib import Path\nroot = Path.cwd()\nif not (root / 'src').exists():\n    root = root.parent\nsys.path.insert(0, str(root))\nfrom sklearn.model_selection import train_test_split\nfrom src.data_pipeline import load_source_dataset, clean_and_split_features\nfrom src.model_pipeline import build_model\nfrom src.evaluate import evaluate_model\nframe = load_source_dataset()\nfeatures, target = clean_and_split_features(frame)\nX_train, X_test, y_train, y_test = train_test_split(features, target, test_size=0.2, random_state=42, stratify=target)\nmodel = build_model(features.columns.tolist()).fit(X_train, y_train)\nevaluate_model(model, X_test, y_test)",
])

write("06_prediction_demo.ipynb", [
    "# 06 - Prediction demo",
    "import sys\nfrom pathlib import Path\nroot = Path.cwd()\nif not (root / 'src').exists():\n    root = root.parent\nsys.path.insert(0, str(root))\nimport joblib\nimport pandas as PathFrame\nmodel = joblib.load(root / 'models' / 'breast_cancer_model.joblib')\ndata = PathFrame.read_csv(root / 'data' / 'processed' / 'breast_cancer_processed.csv')\nsample = data.drop(columns=['target']).iloc[[0]]\nmodel.predict(sample).tolist(), model.predict_proba(sample).tolist()",
])
