from contextlib import asynccontextmanager
from time import perf_counter

from fastapi import FastAPI

from app.config import EDGE_NODE_COUNT, INCOMING_FILE, PROCESSED_FILE, SAMPLES_PER_EDGE_CALL
from app.ml_model import FogMLModel
from app.simulator import EdgeSimulator
from app.storage import CloudStorage

ml_engine = FogMLModel()


@asynccontextmanager
async def lifespan(app: FastAPI):
    ml_engine.train_and_save()
    yield


app = FastAPI(
    title="3-Tier Edge Fog Cloud Simulator",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
def root():
    return {"message": "Edge-Fog-Cloud Simulator API is running"}


@app.post("/simulate")
def simulate_pipeline():
    total_raw = []
    total_forwarded = []
    total_processed = []

    start = perf_counter()

    for i in range(1, EDGE_NODE_COUNT + 1):
        edge = EdgeSimulator(edge_node=f"edge_{i}")

        raw_records = edge.generate_sensor_data(count=SAMPLES_PER_EDGE_CALL)
        total_raw.extend(raw_records)

        forwarded_records = edge.edge_filter(raw_records)
        total_forwarded.extend(forwarded_records)

    CloudStorage.append_csv(INCOMING_FILE, total_raw)

    if total_forwarded:
        predictions = ml_engine.predict(total_forwarded)

        for record, pred in zip(total_forwarded, predictions):
            record["fog_prediction"] = pred
            total_processed.append(record)

        CloudStorage.append_csv(PROCESSED_FILE, total_processed)

    summary = CloudStorage.compute_summary()
    latency_ms = round((perf_counter() - start) * 1000, 2)

    return {
        "raw_records_generated": len(total_raw),
        "records_forwarded_by_edge": len(total_forwarded),
        "records_processed_by_fog": len(total_processed),
        "latency_ms": latency_ms,
        "summary": summary,
        "sample_processed_records": total_processed[:5],
    }


@app.get("/analytics")
def analytics():
    return CloudStorage.compute_summary()


@app.get("/processed-data")
def processed_data():
    df = CloudStorage.get_processed_data()
    return df.to_dict(orient="records")


@app.post("/retrain-model")
def retrain_model():
    metrics = ml_engine.train_and_save()
    return {
        "message": "Model retrained successfully",
        "metrics": metrics,
    }