# Heightmap Service (MVP)

Two-endpoint backend for Base44’s UE5 Heightmap Generator.

## Endpoints
- POST /heightmap/generate → start a job, returns { job_id }
- GET  /heightmap/jobs/{job_id} → job status + artifact URLs

## Run locally
python -m venv .venv && .\.venv\Scripts\Activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
