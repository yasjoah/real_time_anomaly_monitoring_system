# backend/processor.py

from data.buffer import DataBuffer
from anomaly import AnomalyDetector
from alert import AlertManager

class StreamProcessor:
    def __init__(self):
        self.buffer = DataBuffer()
        self.detectors = {}
        self.alerts = AlertManager()

    def process(self, data):
        machine_id = data.machine_id

        # ---- Buffer ----
        self.buffer.add(machine_id, data.dict())

        # ---- Get window ----
        window = self.buffer.get_window(machine_id, "vibration")

        # ---- Detector per machine ----
        if machine_id not in self.detectors:
            self.detectors[machine_id] = AnomalyDetector()

        detector = self.detectors[machine_id]

        # ---- Detect ----
        is_anomaly = bool(detector.update(window))

        # ---- Alert ----
        should_alert = False
        if is_anomaly:
            should_alert = self.alerts.should_alert(machine_id)

        return {
            "machine_id": machine_id,
            "anomaly": bool(is_anomaly),
            "alert_triggered": bool(should_alert)
        }