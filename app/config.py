from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

INCOMING_FILE = DATA_DIR / "incoming_data.csv"
PROCESSED_FILE = DATA_DIR / "processed_data.csv"
SUMMARY_FILE = DATA_DIR / "analytics_summary.json"
MODEL_FILE = DATA_DIR / "decision_tree_model.joblib"

EDGE_NODE_COUNT = 3
SAMPLES_PER_EDGE_CALL = 5