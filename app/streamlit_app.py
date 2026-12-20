import sys
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

MODEL_PATH = ROOT / "models" / "breast_cancer_model.joblib"
DATA_PATH = ROOT / "data" / "processed" / "breast_cancer_processed.csv"

st.set_page_config(page_title="Cancer Detection ML", layout="wide")
st.title("Breast Cancer Classification")
st.caption("Real scikit-learn Wisconsin Breast Cancer dataset")

role = st.sidebar.radio("Dashboard", ["User / Analyst", "Admin"])

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


model = load_model()
data = load_data()
feature_names = [column for column in data.columns if column != "target"]

if role == "Admin":
    st.subheader("Model and dataset administration")
    st.metric("Training rows", len(data))
    st.metric("Features", len(feature_names))
    st.metric("Model file", MODEL_PATH.name)
    st.dataframe(data.head(20), hide_index=True)
    st.download_button(
        "Download processed dataset",
        data.to_csv(index=False).encode("utf-8"),
        "breast_cancer_processed.csv",
        "text/csv",
        width="stretch",
    )
else:
    st.subheader("Prediction")
    st.caption("Enter feature values or load the sample input CSV.")
    uploaded = st.file_uploader("Upload sample input CSV", type=["csv"])
    uploaded_values = {}
    if uploaded:
        try:
            uploaded_frame = pd.read_csv(uploaded)
            missing = [name for name in feature_names if name not in uploaded_frame.columns]
            if missing:
                st.error("Missing columns: " + ", ".join(missing))
            else:
                for name in feature_names:
                    uploaded_values[name] = float(uploaded_frame.iloc[0][name])
        except Exception as error:
            st.error(f"Could not read uploaded CSV: {error}")

    selected = {}
    for index, name in enumerate(feature_names):
        default = uploaded_values.get(name, float(data[name].median()))
        selected[name] = st.number_input(name, value=default, key=f"feature_{index}")

    if st.button("Predict", type="primary", width="stretch"):
        frame = pd.DataFrame([selected])
        prediction = int(model.predict(frame)[0])
        probability = float(model.predict_proba(frame)[0][prediction])
        label = "Malignant" if prediction == 0 else "Benign"
        st.success(f"Prediction: {label} ({probability:.1%} confidence)")
        st.caption("For research/demonstration only; not medical advice.")

    st.subheader("Dataset overview")
    st.dataframe(data.describe().T, width="stretch")
