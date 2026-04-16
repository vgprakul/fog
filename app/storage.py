import json
from pathlib import Path

import pandas as pd

from app.config import INCOMING_FILE, PROCESSED_FILE, SUMMARY_FILE


class CloudStorage:
    @staticmethod
    def append_csv(file_path: Path, rows: list[dict]):
        if not rows:
            return

        df = pd.DataFrame(rows)

        if file_path.exists() and file_path.stat().st_size > 0:
            df.to_csv(file_path, mode="a", index=False, header=False)
        else:
            df.to_csv(file_path, mode="w", index=False, header=True)

    @staticmethod
    def compute_summary() -> dict:
        if not PROCESSED_FILE.exists() or PROCESSED_FILE.stat().st_size == 0:
            summary = {
                "total_processed_records": 0,
                "normal_count": 0,
                "warning_count": 0,
                "critical_count": 0,
                "avg_temperature": 0,
                "avg_humidity": 0,
                "avg_air_quality": 0,
                "avg_traffic_density": 0,
                "avg_heart_rate": 0,
            }
        else:
            df = pd.read_csv(PROCESSED_FILE)

            summary = {
                "total_processed_records": int(len(df)),
                "normal_count": int((df["fog_prediction"] == "Normal").sum()),
                "warning_count": int((df["fog_prediction"] == "Warning").sum()),
                "critical_count": int((df["fog_prediction"] == "Critical").sum()),
                "avg_temperature": round(float(df["temperature"].mean()), 2),
                "avg_humidity": round(float(df["humidity"].mean()), 2),
                "avg_air_quality": round(float(df["air_quality"].mean()), 2),
                "avg_traffic_density": round(float(df["traffic_density"].mean()), 2),
                "avg_heart_rate": round(float(df["heart_rate"].mean()), 2),
            }

        with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=4)

        return summary

    @staticmethod
    def get_processed_data() -> pd.DataFrame:
        if PROCESSED_FILE.exists() and PROCESSED_FILE.stat().st_size > 0:
            return pd.read_csv(PROCESSED_FILE)
        return pd.DataFrame()