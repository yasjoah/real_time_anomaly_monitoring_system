# backend/main.py

from fastapi import FastAPI
from models import SensorData
from processor import StreamProcessor

app = FastAPI()
processor = StreamProcessor()

@app.post("/ingest")
def ingest(data: SensorData):
    result = processor.process(data)
    print(result)
    return result
