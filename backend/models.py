from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class QuantumCircuitModel(Base):
    __tablename__ = "circuits"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    qasm = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False)

class JobModel(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    circuit_id = Column(Integer, nullable=False)
    backend = Column(String(120), nullable=False)
    status = Column(String(30), nullable=False)
    result = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False)
