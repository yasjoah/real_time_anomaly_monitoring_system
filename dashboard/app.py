import streamlit as st
import requests
import time
import numpy as np
import matplotlib.pyplot as plt

API_URL = "http://127.0.0.1:8000/ingest"

st.title("🏭 Machine Monitoring Dashboard")

machine_id = st.selectbox("Select Machine", ["machine_1", "machine_2", "machine_3"])

data_buffer = []
anomaly_flags = []

chart = st.empty()
fft_chart = st.empty()

def simulate_data(t):
    # simple synthetic feed for visualization
    val = 0.5 + 0.1 * np.sin(0.1 * t)
    if t > 50:
        val += np.random.uniform(1, 2)
    return val

t = 0

while True:
    vibration = simulate_data(t)

    payload = {
        "machine_id": machine_id,
        "vibration": float(vibration),
        "temperature": 60,
        "rpm": 1500,
        "timestamp": time.time()
    }

    try:
        res = requests.post(API_URL, json=payload).json()
        is_anomaly = res["anomaly"]
    except:
        is_anomaly = False

    data_buffer.append(vibration)
    anomaly_flags.append(is_anomaly)

    if len(data_buffer) > 100:
        data_buffer.pop(0)
        anomaly_flags.pop(0)

    # ---- Plot signal ----
    fig, ax = plt.subplots()
    ax.plot(data_buffer, label="Vibration")

    for i, flag in enumerate(anomaly_flags):
        if flag:
            ax.scatter(i, data_buffer[i], color='red')

    ax.set_title("Real-Time Vibration Signal")
    ax.legend()

    chart.pyplot(fig)

    # ---- FFT ----
    if len(data_buffer) > 20:
        arr = np.array(data_buffer)
        fft_vals = np.fft.fft(arr)
        magnitudes = np.abs(fft_vals)
        magnitudes[0] = 0

        fig2, ax2 = plt.subplots()
        ax2.plot(magnitudes)
        ax2.set_title("Frequency Spectrum (FFT)")

        fft_chart.pyplot(fig2)

    time.sleep(0.5)
    t += 1