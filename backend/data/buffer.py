# data/buffer.py

from collections import deque

WINDOW_SIZE = 64

class DataBuffer:
    def __init__(self):
        # { machine_id: { signal: deque } }
        self.buffers = {}

    def add(self, machine_id, data):
        if machine_id not in self.buffers:
            self.buffers[machine_id] = {
                "vibration": deque(maxlen=WINDOW_SIZE),
                "temperature": deque(maxlen=WINDOW_SIZE),
                "rpm": deque(maxlen=WINDOW_SIZE)
            }

        for key in ["vibration", "temperature", "rpm"]:
            self.buffers[machine_id][key].append(data[key])

    def get_window(self, machine_id, signal):
        if machine_id not in self.buffers:
            return []

        return list(self.buffers[machine_id][signal])