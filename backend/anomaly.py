# backend/anomaly.py

import numpy as np

Z_THRESHOLD = 3
FFT_THRESHOLD = 5

class AnomalyDetector:
    def update(self, values):
        if len(values) < 10:
            return False

        arr = np.array(values)

        # ---- TIME DOMAIN ----
        mean = np.mean(arr)
        std = np.std(arr)
        z_score = 0 if std == 0 else (arr[-1] - mean) / std
        time_anomaly = abs(z_score) > Z_THRESHOLD

        # ---- FREQUENCY DOMAIN ----
        fft_vals = np.fft.fft(arr)
        magnitudes = np.abs(fft_vals)
        magnitudes[0] = 0

        peak = np.max(magnitudes)
        freq_anomaly = peak > FFT_THRESHOLD

        return time_anomaly or freq_anomaly