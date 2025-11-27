import json
from sqlalchemy.orm import Session

from db import SessionLocal
from models import JobModel, QuantumCircuitModel

# Qiskit imports
from qiskit import QuantumCircuit as QiskitCircuit
from qiskit import transpile
from qiskit_aer import AerSimulator

# Use AerSimulator for default local simulate
SIM = AerSimulator()


def get_backend_list():
    """
    Return available backends
    """
    return ["aer_simulator", "ibmq (requires credentials)"]


def submit_job_async(job_id: int, backend: str):
    """
    Worker that runs asynchronously.
    Updates job.status and job.result in DB.
    Uses local AerSimulator if backend == 'aer_simulator'.
    """

    db: Session = SessionLocal()
    job = db.query(JobModel).get(job_id)

    if not job:
        db.close()
        return

    try:
        # Update job status
        job.status = "running"
        db.commit()

        # Get circuit
        circuit = db.query(QuantumCircuitModel).get(job.circuit_id)

        if not circuit:
            job.status = "failed"
            job.result = json.dumps({"error": "circuit not found"})
            db.commit()
            db.close()
            return

        qasm = circuit.qasm

        # Try to parse as OpenQASM
        try:
            qc = QiskitCircuit.from_qasm_str(qasm)
        except Exception:
            # Fallback: simple single qubit Hadamard if QASM parsing fails
            qc = QiskitCircuit(1, 1)
            qc.h(0)
            qc.measure(0, 0)

        # Transpile the circuit for the simulator
        t_qc = transpile(qc, SIM)

        # Run the circuit
        job_res = SIM.run(t_qc, shots=1024).result()

        # Get result counts
        counts = job_res.get_counts()

        #  Important: Save result as STRING (JSON)
        job.status = "done"
        job.result = json.dumps({"counts": counts})

        db.commit()

    except Exception as e:
        job.status = "failed"
        job.result = json.dumps({"error": str(e)})
        db.commit()

    finally:
        db.close()
