import pandas as pd
import requests
import streamlit as st
import matplotlib.pyplot as plt

API_BASE = "http://127.0.0.1:8000"


def check_backend():
    try:
        response = requests.get(f"{API_BASE}/", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


def safe_get(endpoint):
    try:
        response = requests.get(f"{API_BASE}{endpoint}", timeout=10)
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.RequestException as e:
        return None, str(e)


def safe_post(endpoint):
    try:
        response = requests.post(f"{API_BASE}{endpoint}", timeout=20)
        response.raise_for_status()
        return response.json(), None
    except requests.exceptions.RequestException as e:
        return None, str(e)


st.set_page_config(page_title="Edge Fog Cloud Dashboard", layout="wide")
st.title("Simulation of a 3-Tier Edge–Fog–Cloud Architecture")
st.write("Smart City / IoT Analytics Dashboard")

backend_running = check_backend()

if not backend_running:
    st.error("FastAPI backend is not running.")
    st.info("Start the backend first using this command:")
    st.code("python -m uvicorn app.main:app --reload")
    st.stop()

col1, col2 = st.columns(2)

with col1:
    if st.button("Run Simulation"):
        result, error = safe_post("/simulate")
        if error:
            st.error(f"Failed to run simulation: {error}")
        else:
            st.success("Simulation completed successfully")
            st.json(result)

with col2:
    if st.button("Retrain ML Model"):
        result, error = safe_post("/retrain-model")
        if error:
            st.error(f"Failed to retrain model: {error}")
        else:
            st.success("Model retrained successfully")
            st.json(result)

st.subheader("Cloud Analytics Summary")
summary, error = safe_get("/analytics")

if error:
    st.error(f"Could not load analytics: {error}")
else:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Processed", summary["total_processed_records"])
    m2.metric("Normal", summary["normal_count"])
    m3.metric("Warning", summary["warning_count"])
    m4.metric("Critical", summary["critical_count"])

    st.write("### Average Sensor Values")
    avg_df = pd.DataFrame({
        "Metric": [
            "Temperature",
            "Humidity",
            "Air Quality",
            "Traffic Density",
            "Heart Rate",
        ],
        "Value": [
            summary["avg_temperature"],
            summary["avg_humidity"],
            summary["avg_air_quality"],
            summary["avg_traffic_density"],
            summary["avg_heart_rate"],
        ],
    })
    st.dataframe(avg_df, use_container_width=True)

st.subheader("Processed Data")
data, error = safe_get("/processed-data")

if error:
    st.error(f"Could not load processed data: {error}")
else:
    if data:
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)

        st.write("### Fog Prediction Distribution")
        counts = df["fog_prediction"].value_counts()
        fig1, ax1 = plt.subplots()
        ax1.bar(counts.index, counts.values)
        ax1.set_xlabel("Class")
        ax1.set_ylabel("Count")
        ax1.set_title("Prediction Counts")
        st.pyplot(fig1)

        st.write("### Temperature Over Time")
        fig2, ax2 = plt.subplots()
        ax2.plot(df.index, df["temperature"])
        ax2.set_xlabel("Record Index")
        ax2.set_ylabel("Temperature")
        ax2.set_title("Temperature Trend")
        st.pyplot(fig2)

        st.write("### Air Quality Over Time")
        fig3, ax3 = plt.subplots()
        ax3.plot(df.index, df["air_quality"])
        ax3.set_xlabel("Record Index")
        ax3.set_ylabel("Air Quality")
        ax3.set_title("Air Quality Trend")
        st.pyplot(fig3)
    else:
        st.info("No processed data available yet. Click 'Run Simulation'.")