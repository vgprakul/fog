from pydantic import BaseModel


class SensorRecord(BaseModel):
    timestamp: str
    sensor_id: str
    edge_node: str
    temperature: float
    humidity: float
    air_quality: float
    traffic_density: float
    heart_rate: float


class ProcessedRecord(SensorRecord):
    edge_flag: str
    fog_prediction: str