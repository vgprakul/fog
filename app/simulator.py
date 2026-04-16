import random
from typing import List

from app.utils import get_timestamp


class EdgeSimulator:
    def __init__(self, edge_node: str):
        self.edge_node = edge_node

    def generate_sensor_data(self, count: int = 5) -> List[dict]:
        records = []

        for i in range(count):
            record = {
                "timestamp": get_timestamp(),
                "sensor_id": f"sensor_{self.edge_node}_{i + 1}",
                "edge_node": self.edge_node,
                "temperature": round(random.uniform(15, 45), 2),
                "humidity": round(random.uniform(20, 95), 2),
                "air_quality": round(random.uniform(40, 250), 2),
                "traffic_density": round(random.uniform(5, 100), 2),
                "heart_rate": round(random.uniform(50, 150), 2),
            }
            records.append(record)

        return records

    def edge_filter(self, records: List[dict]) -> List[dict]:
        forwarded = []

        for record in records:
            is_relevant = (
                record["temperature"] > 35
                or record["air_quality"] > 120
                or record["traffic_density"] > 60
                or record["heart_rate"] > 100
            )

            if is_relevant:
                record["edge_flag"] = "Forwarded"
                forwarded.append(record)

        return forwarded