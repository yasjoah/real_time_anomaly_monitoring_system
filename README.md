# Real-Time Anomaly Monitoring System

A real-time industrial machine monitoring pipeline that ingests streaming sensor data, detects anomalies using statistical and signal-processing techniques, and visualizes results on a live dashboard. Built to mirror predictive-maintenance workflows where early fault detection matters.

## Features

- **Streaming ingestion** — FastAPI endpoint accepts continuous sensor readings from multiple machines
- **Sliding-window buffer** — Per-machine rolling windows (64 samples) for vibration, temperature, and RPM
- **Two-layer anomaly detection**
  - **Time domain** — Z-score on the latest vibration sample vs. window mean/std
  - **Frequency domain** — FFT peak magnitude to catch periodic faults invisible in the time series
- **Alert cooldown** — Suppresses repeat alerts per machine (30 s) to reduce noise
- **Edge simulator** — Generates realistic multi-machine sensor streams with degradation, spikes, and imbalance
- **Live dashboard** — Streamlit UI with real-time vibration plots, anomaly markers, and FFT spectrum

## Architecture

```mermaid
flowchart LR
    subgraph sources [Data Sources]
        ES[Edge Simulator]
        DB[Streamlit Dashboard]
    end

    subgraph backend [Backend - FastAPI]
        ING["/ingest"]
        BUF[DataBuffer]
        DET[AnomalyDetector]
        ALT[AlertManager]
    end

    subgraph viz [Visualization]
        ST[Streamlit Charts]
    end

    ES --> ING
    DB --> ING
    ING --> BUF --> DET --> ALT
    ING --> ST
```

## Project Structure

```
real_time_anomaly_monitoring_system/
├── backend/
│   ├── main.py           # FastAPI app and /ingest endpoint
│   ├── processor.py      # Orchestrates buffer → detect → alert
│   ├── anomaly.py        # Z-score + FFT detection logic
│   ├── alert.py          # Per-machine alert cooldown
│   ├── models.py         # Pydantic schemas
│   └── data/
│       └── buffer.py     # Sliding-window storage per machine
├── dashboard/
│   └── app.py            # Streamlit real-time visualization
├── edge_simulator/
│   └── simulator.py      # Multi-machine sensor data generator
└── requirements.txt
```

## How Detection Works

For each ingested reading, the processor:

1. Appends the sample to the machine's rolling buffer
2. Waits until at least **10 samples** are collected before scoring
3. Runs **time-domain** analysis: flags if `|z-score| > 3` on the latest vibration value
4. Runs **frequency-domain** analysis: FFT on the vibration window; flags if peak magnitude `> 5` (DC component excluded)
5. Returns `anomaly: true` if either layer fires; triggers an alert only if the cooldown allows

| Parameter        | Default | Location              |
|------------------|---------|-----------------------|
| Window size      | 64      | `backend/data/buffer.py` |
| Z-score threshold| 3       | `backend/anomaly.py`  |
| FFT peak threshold | 5     | `backend/anomaly.py`  |
| Alert cooldown   | 30 s    | `backend/alert.py`    |
| Min samples      | 10      | `backend/anomaly.py`  |

## Simulated Fault Scenarios

The edge simulator models three machines with distinct failure modes:

| Machine    | Behavior |
|------------|----------|
| `machine_1` | Gradual vibration increase and slow temperature rise (degradation) |
| `machine_2` | Sudden vibration spikes and overheating after ~40 s |
| `machine_3` | Periodic imbalance (added sine component) after ~50 s |

## Prerequisites

- Python 3.9+
- pip

## Installation

```bash
git clone <repository-url>
cd real_time_anomaly_monitoring_system-main
pip install -r requirements.txt
```

## Running the System

Start each component in a **separate terminal**. Run the backend first.

### 1. Backend API

```bash
cd backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

API docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 2. Data source (choose one)

**Edge simulator** — recommended for multi-machine testing:

```bash
python edge_simulator/simulator.py
```

**Streamlit dashboard** — includes its own synthetic feed and charts:

```bash
streamlit run dashboard/app.py
```

You can run the simulator and dashboard together; both POST to the same `/ingest` endpoint.

## API

### `POST /ingest`

Ingest a single sensor reading.

**Request body:**

```json
{
  "machine_id": "machine_1",
  "vibration": 0.52,
  "temperature": 61.2,
  "rpm": 1498.5,
  "timestamp": 1718880000.0
}
```

**Response:**

```json
{
  "machine_id": "machine_1",
  "anomaly": false,
  "alert_triggered": false
}
```

| Field             | Description |
|-------------------|-------------|
| `anomaly`         | Whether the current reading was flagged by the detector |
| `alert_triggered` | Whether an alert was emitted (respects cooldown) |

## Tech Stack

| Layer        | Technology |
|--------------|------------|
| API          | FastAPI, Uvicorn, Pydantic |
| Detection    | NumPy (statistics + FFT) |
| Dashboard    | Streamlit, Matplotlib |
| Simulation   | Python `requests` |

## Design Notes

- **Per-machine state** — Each machine gets its own buffer, detector instance, and alert timer
- **JSON-safe types** — Detection results are cast to native Python `bool` before serialization (NumPy booleans are not JSON-serializable)
- **Vibration-first** — Detection currently runs on the vibration signal; temperature and RPM are buffered for future use

## Possible Extensions

- Expose buffered history and alert log via REST endpoints
- Add spike/rate-of-change detection for sudden transients
- Persist windows and alerts to a time-series database
- WebSocket push for dashboard updates instead of polling
- Per-signal thresholds and multi-sensor fusion

## License

Add your license here.
