import os, json
from io import BytesIO
from typing import List
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from minio import Minio
from minio.error import S3Error

BUCKET = os.getenv("BUCKET_NAME", "price-data")

def mclient():
    endpoint   = os.getenv("MINIO_ENDPOINT", "minio:9000")  # host:port
    access_key = os.getenv("ACCESS_KEY")
    secret_key = os.getenv("SECRET_KEY")
    secure     = os.getenv("MINIO_SECURE", "false").lower() == "true"
    if not access_key or not secret_key:
        raise RuntimeError("ACCESS_KEY/SECRET_KEY not set")
    c = Minio(endpoint, access_key=access_key, secret_key=secret_key, secure=secure)
    if not c.bucket_exists(BUCKET):
        c.make_bucket(BUCKET)
    return c

class PriceItem(BaseModel):
    estonian_time: str
    price: float
    timestamp: int

app = FastAPI()

@app.get("/healthz")
def healthz():
    return {"ok": True}

@app.get("/api/prices")
def get_prices(day: str = Query(..., description="YYYY-MM-DD, e.g. 2025-09-29")):
    c = mclient()
    name = f"{day}.json"
    try:
        obj = c.get_object(BUCKET, name)
        data = obj.read().decode()
        obj.close(); obj.release_conn()
        return json.loads(data)
    except S3Error:
        raise HTTPException(status_code=404, detail="Not found")

@app.post("/api/prices")
def put_prices(items: List[PriceItem], day: str = Query(..., description="YYYY-MM-DD")):
    c = mclient()
    payload = json.dumps([i.dict() for i in items]).encode()
    c.put_object(BUCKET, f"{day}.json", BytesIO(payload), len(payload), content_type="application/json")
    return {"stored": f"{day}.json"}

