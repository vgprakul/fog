from datetime import datetime


def get_timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def label_rule(
    temperature: float,
    humidity: float,
    air_quality: float,
    traffic_density: float,
    heart_rate: float,
) -> str:
    critical_conditions = 0
    warning_conditions = 0

    if temperature > 42 or temperature < 10:
        critical_conditions += 1
    elif temperature > 36:
        warning_conditions += 1

    if humidity > 85 or humidity < 20:
        warning_conditions += 1

    if air_quality > 220:
        critical_conditions += 1
    elif air_quality > 140:
        warning_conditions += 1

    if traffic_density > 90:
        critical_conditions += 1
    elif traffic_density > 70:
        warning_conditions += 1

    if heart_rate > 140 or heart_rate < 45:
        critical_conditions += 1
    elif heart_rate > 110:
        warning_conditions += 1

    if critical_conditions >= 1:
        return "Critical"
    if warning_conditions >= 2:
        return "Warning"
    return "Normal"