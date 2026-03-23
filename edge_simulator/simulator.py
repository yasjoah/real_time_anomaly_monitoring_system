# edge_simulator/simulator.py

import time
import requests
import random
import math

URL = "http://localhost:8000/ingest"

MACHINES = ["machine_1", "machine_2", "machine_3"]

def generate_vibration(machine_id, t):
    """
    Simulate realistic vibration signal:
    - base periodic motion (rotation)
    - harmonics
    - noise
    - gradual degradation
    - sudden fault injection
    """

    # ---- Base rotational signal ----
    base_freq = 0.1  # fundamental frequency
    vibration = 0.5 + 0.1 * math.sin(2 * math.pi * base_freq * t)

    # ---- Harmonics (real machines have these) ----
    vibration += 0.05 * math.sin(2 * math.pi * 2 * base_freq * t)
    vibration += 0.02 * math.sin(2 * math.pi * 3 * base_freq * t)

    # ---- Random sensor noise ----
    vibration += random.uniform(-0.02, 0.02)

    # ---- Gradual degradation (machine_1 slowly worsens) ----
    if machine_id == "machine_1":
        degradation = 0.0005 * t
        vibration += degradation

    # ---- Sudden fault (machine_2 spikes after time) ----
    if machine_id == "machine_2" and t > 80:
        vibration += random.uniform(1.0, 1.5)

    # ---- Periodic anomaly (machine_3 develops imbalance) ----
    if machine_id == "machine_3" and t > 100:
        vibration += 0.3 * math.sin(2 * math.pi * 0.5 * t)

    return vibration


def generate_temperature(machine_id, t):
    temp = 60 + random.uniform(-1, 1)

    # Gradual overheating
    if machine_id == "machine_1":
        temp += 0.01 * t

    # Sudden overheating
    if machine_id == "machine_2" and t > 80:
        temp += random.uniform(10, 20)

    return temp


def generate_rpm():
    return 1500 + random.uniform(-30, 30)


def generate_data(machine_id, t):
    return {
        "machine_id": machine_id,
        "vibration": generate_vibration(machine_id, t),
        "temperature": generate_temperature(machine_id, t),
        "rpm": generate_rpm(),
        "timestamp": time.time()
    }


def main():
    t = 0

    while True:
        for machine_id in MACHINES:
            data = generate_data(machine_id, t)

            try:
                requests.post(URL, json=data)
            except Exception as e:
                print(f"Error sending data: {e}")

        time.sleep(0.5)
        t += 1


if __name__ == "__main__":
    main()