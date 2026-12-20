from pathlib import Path

import joblib
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = ROOT / "data" / "external" / "raw" / "OnlineNewsPopularity.csv"
PROCESSED_PATH = ROOT / "data" / "external" / "processed" / "online_news_popularity_processed.csv"
MODEL_PATH = ROOT / "models" / "public_website_popularity.joblib"


def render_pds_modules():
    st.title("PDS application modules")
    role = st.segmented_control("Demo role", ["Admin", "User / Analyst"], default="User / Analyst")

    tabs = st.tabs(
        [
            "Data upload",
            "Data explorer",
            "Insights",
            "Prediction",
            "Model management",
            "Reports",
        ]
    )

    processed = pd.read_csv(PROCESSED_PATH)

    with tabs[0]:
        st.subheader("Dataset upload and validation")
        uploaded = st.file_uploader("Upload CSV", type=["csv"])
        if uploaded:
            frame = pd.read_csv(uploaded)
            st.write(f"Rows: {len(frame)}; columns: {len(frame.columns)}")
            st.dataframe(frame.head(), hide_index=True)
            required = set(processed.drop(columns=["high_popularity"]).columns)
            missing = sorted(required.difference(frame.columns))
            if missing:
                st.error(f"Missing required columns: {missing[:10]}{'...' if len(missing) > 10 else ''}")
            else:
                st.success("Schema contains all required model features.")

    with tabs[1]:
        st.subheader("Data explorer")
        st.dataframe(processed.head(100), hide_index=True)
        st.caption("Summary statistics")
        st.dataframe(processed.describe().T, width="stretch")

    with tabs[2]:
        st.subheader("Insights")
        c1, c2 = st.columns(2)
        c1.metric("Rows", len(processed))
        c2.metric("Features", len(processed.columns) - 1)
        st.bar_chart(processed["high_popularity"].value_counts().sort_index())

    with tabs[3]:
        st.subheader("Single prediction")
        feature_names = [column for column in processed.columns if column != "high_popularity"]
        selected = {}
        for name in feature_names:
            selected[name] = st.number_input(name, value=float(processed[name].median()), key=f"pds_{name}")
        if st.button("Predict", type="primary", width="stretch"):
            model = joblib.load(MODEL_PATH)
            prediction = int(model.predict(pd.DataFrame([selected]))[0])
            probability = float(model.predict_proba(pd.DataFrame([selected]))[0][prediction])
            st.success(
                f"High popularity: {'Yes' if prediction else 'No'} "
                f"({probability:.1%} model probability)"
            )

        st.subheader("Batch prediction")
        batch = st.file_uploader("Upload prediction CSV", type=["csv"], key="batch")
        if batch:
            frame = pd.read_csv(batch)
            missing = [name for name in feature_names if name not in frame.columns]
            if missing:
                st.error(f"Missing columns: {missing[:10]}")
            else:
                model = joblib.load(MODEL_PATH)
                predictions = model.predict(frame[feature_names])
                output = frame.copy()
                output["prediction"] = predictions
                st.dataframe(output.head(), hide_index=True)
                st.download_button(
                    "Download predictions CSV",
                    output.to_csv(index=False).encode("utf-8"),
                    "predictions.csv",
                    "text/csv",
                )

    with tabs[4]:
        st.subheader("Model management")
        st.write("Active model:", MODEL_PATH.name)
        st.write("Dataset:", PROCESSED_PATH.name)
        if role == "Admin":
            st.info("Admin controls: retraining is available from scripts/train_public_website_model.py.")
        else:
            st.caption("Model management is read-only for User / Analyst.")

    with tabs[5]:
        st.subheader("Reports and export")
        st.download_button(
            "Download processed dataset CSV",
            processed.to_csv(index=False).encode("utf-8"),
            "processed_data.csv",
            "text/csv",
            width="stretch",
        )
