# backend/alert.py
import time

COOLDOWN_SECONDS = 30

class AlertManager:
    def __init__(self):
        self.last_alert_time = {}

    def should_alert(self, machine_id):
        now = time.time()

        if machine_id not in self.last_alert_time:
            self.last_alert_time[machine_id] = now
            return True

        if now - self.last_alert_time[machine_id] > COOLDOWN_SECONDS:
            self.last_alert_time[machine_id] = now
            return True

        return False