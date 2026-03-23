from pydantic import BaseModel
from typing import Optional

class SensorData(BaseModel):
    machine_id: str
    vibration: float
    temperature: float
    rpm: float
    timestamp: float


class AnomalyResult(BaseModel):
    machine_id: str
    anomaly: bool
    alert_triggered: bool
    score: Optional[float] = None