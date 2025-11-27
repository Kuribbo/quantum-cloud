# backend/Dockerfile
FROM python:3.11-bullseye

WORKDIR /app

# sistema deps para qiskit-aer
RUN apt-get update && apt-get install -y build-essential libgomp1 git && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV DATABASE_URL=sqlite:///./quantum_lab.db
EXPOSE 8000

CMD ["./start.sh"]
