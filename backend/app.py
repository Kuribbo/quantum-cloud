import os
import json
import threading
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from db import SessionLocal, init_db
from models import QuantumCircuitModel, JobModel
from quantum_runner import submit_job_async, get_backend_list

# init DB
init_db()

app = FastAPI(title="Quantum Cloud Lab API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic schemas
class CircuitCreate(BaseModel):
    name: str
    description: str = ""
    qasm: str

class CircuitOut(BaseModel):
    id: int
    name: str
    description: str
    qasm: str
    created_at: datetime

class JobCreate(BaseModel):
    circuit_id: int
    backend: str = "aer_simulator"  # default to local simulator

class JobOut(BaseModel):
    id: int
    circuit_id: int
    backend: str
    status: str
    result: dict | None
    created_at: datetime

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# API endpoints
@app.post("/circuits", response_model=CircuitOut, status_code=201)
def create_circuit(payload: CircuitCreate):
    db = SessionLocal()
    c = QuantumCircuitModel(name=payload.name,
                            description=payload.description,
                            qasm=payload.qasm,
                            created_at=datetime.utcnow())
    db.add(c)
    db.commit()
    db.refresh(c)
    db.close()
    return c

@app.get("/circuits", response_model=list[CircuitOut])
def list_circuits():
    db = SessionLocal()
    rows = db.query(QuantumCircuitModel).all()
    db.close()
    return rows

@app.get("/circuits/{circuit_id}", response_model=CircuitOut)
def get_circuit(circuit_id: int):
    db = SessionLocal()
    c = db.query(QuantumCircuitModel).get(circuit_id)
    db.close()
    if not c:
        raise HTTPException(404, "circuit not found")
    return c

@app.put("/circuits/{circuit_id}", response_model=CircuitOut)
def update_circuit(circuit_id: int, payload: CircuitCreate):
    db = SessionLocal()
    c = db.query(QuantumCircuitModel).get(circuit_id)
    if not c:
        db.close()
        raise HTTPException(404, "circuit not found")
    c.name = payload.name
    c.description = payload.description
    c.qasm = payload.qasm
    db.commit()
    db.refresh(c)
    db.close()
    return c

@app.delete("/circuits/{circuit_id}", status_code=204)
def delete_circuit(circuit_id: int):
    db = SessionLocal()
    c = db.query(QuantumCircuitModel).get(circuit_id)
    if not c:
        db.close()
        raise HTTPException(404, "circuit not found")
    db.delete(c)
    db.commit()
    db.close()
    return

@app.post("/jobs", response_model=JobOut, status_code=201)
def create_job(payload: JobCreate):
    db = SessionLocal()
    c = db.query(QuantumCircuitModel).get(payload.circuit_id)
    if not c:
        db.close()
        raise HTTPException(404, "circuit not found")

    job = JobModel(circuit_id=payload.circuit_id,
                   backend=payload.backend,
                   status="queued",
                   result=None,
                   created_at=datetime.utcnow())
    db.add(job)
    db.commit()
    db.refresh(job)
    jid = job.id
    db.close()

    # submit async
    thread = threading.Thread(target=submit_job_async, args=(jid, payload.backend))
    thread.start()

    db = SessionLocal()
    job = db.query(JobModel).get(jid)
    db.close()
    return job

@app.get("/jobs", response_model=list[JobOut])
def list_jobs():
    db = SessionLocal()
    rows = db.query(JobModel).all()
    # Convertir result de string JSON a dict
    for r in rows:
        if r.result is not None and isinstance(r.result, str):
            r.result = json.loads(r.result)
    db.close()
    return rows


@app.get("/jobs/{job_id}", response_model=JobOut)
def get_job(job_id: int):
    db = SessionLocal()
    j = db.query(JobModel).get(job_id)
    if j and j.result is not None and isinstance(j.result, str):
        j.result = json.loads(j.result)
    db.close()
    if not j:
        raise HTTPException(404, "job not found")
    return j

@app.get("/backends")
def backends():
    return {"available": get_backend_list()}

# Health
@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat()}
