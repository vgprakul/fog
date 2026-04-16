import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    precision_recall_fscore_support,
)
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

from app.config import MODEL_FILE
from app.utils import label_rule


FEATURES = ["temperature", "humidity", "air_quality", "traffic_density", "heart_rate"]
TARGET = "status"


class FogMLModel:
    def __init__(self):
        self.model = None

    def create_synthetic_training_data(self, n_samples: int = 2000) -> pd.DataFrame:
        rng = np.random.default_rng(42)

        df = pd.DataFrame({
            "temperature": rng.uniform(15, 45, n_samples),
            "humidity": rng.uniform(20, 95, n_samples),
            "air_quality": rng.uniform(40, 250, n_samples),
            "traffic_density": rng.uniform(5, 100, n_samples),
            "heart_rate": rng.uniform(50, 150, n_samples),
        })

        df[TARGET] = df.apply(
            lambda row: label_rule(
                row["temperature"],
                row["humidity"],
                row["air_quality"],
                row["traffic_density"],
                row["heart_rate"],
            ),
            axis=1,
        )

        return df

    def train_and_save(self):
        df = self.create_synthetic_training_data()

        X = df[FEATURES]
        y = df[TARGET]

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        model = DecisionTreeClassifier(max_depth=5, random_state=42)
        model.fit(X_train, y_train)

        y_pred = model.predict(X_test)

        accuracy = accuracy_score(y_test, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, y_pred, average="weighted", zero_division=0
        )
        report = classification_report(y_test, y_pred, zero_division=0)

        joblib.dump(model, MODEL_FILE)
        self.model = model

        return {
            "accuracy": round(float(accuracy), 4),
            "precision": round(float(precision), 4),
            "recall": round(float(recall), 4),
            "f1_score": round(float(f1), 4),
            "report": report,
        }

    def load_model(self):
        self.model = joblib.load(MODEL_FILE)
        return self.model

    def predict(self, records: list[dict]) -> list[str]:
        if self.model is None:
            self.load_model()

        df = pd.DataFrame(records)
        X = df[FEATURES]
        preds = self.model.predict(X)

        return preds.tolist()