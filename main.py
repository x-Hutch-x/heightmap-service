from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from uuid import uuid4
import time, threading

app = FastAPI(
    title="Heightmap Service",
    docs_url="/docs",           # make sure Swagger is mounted
    redoc_url=None,
    openapi_url="/openapi.json" # explicit openapi path
)

@app.get("/")
def health():
    return {"status": "ok", "service": "heightmap"}
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # later: set to your Base44 app URL
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

JOBS = {}

class Erosion(BaseModel):
    enable: bool = False
    iterations: int = 60
    rain: float = 0.4
    sediment: float = 0.5

class Tiling(BaseModel):
    enable: bool = True
    tile_px: int = 4033
    overlap_px: int = 1

class GenerateRequest(BaseModel):
    lat: float
    lon: float
    area_km: float = 10
    resolution_m: int = Field(10, description="10m default; auto-upgrade in US backend")
    format: str = "r16"
    normalize: str = "auto"
    sealevel_mode: str = "flatten"
    water_planarize: bool = True
    denoise: bool = True
    erosion: Erosion = Erosion()
    tiling: Tiling = Tiling()

@app.post("/heightmap/generate")
def generate(req: GenerateRequest):
    job_id = f"hm_{uuid4().hex[:12]}"
    JOBS[job_id] = {"status": "queued", "progress": 0.0, "artifacts": {}, "meta": {}}
    threading.Thread(target=run_pipeline, args=(job_id, req), daemon=True).start()
    return {"job_id": job_id, "status": "queued", "estimate_s": None}

@app.get("/heightmap/jobs/{job_id}")
def get_job(job_id: str):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return {"job_id": job_id, **job}

def run_pipeline(job_id: str, req: GenerateRequest):
    JOBS[job_id]["status"] = "running"; JOBS[job_id]["progress"] = 0.1
    # MOCK WORK (replace with real pipeline later)
    time.sleep(1)
    base = f"https://your-cdn/jobs/{job_id}"
    JOBS[job_id]["artifacts"] = {
        "tiles_zip":      f"{base}/tiles_4033.zip",
        "metadata_json":  f"{base}/metadata.json",
        "slope_png":      f"{base}/slope.png",
        "aspect_png":     f"{base}/aspect.png",
        "mask_water_png": f"{base}/mask_water.png",
        "mask_ocean_png": f"{base}/mask_ocean.png",
    }
    JOBS[job_id]["meta"] = {
        "dem_source": "Copernicus GLO-30",
        "gsd_m": req.resolution_m,
        "pixels": [4033, 4033],
        "elev_range_m": {"min": -12.4, "max": 548.2},
        # later: add z_scale_hint here
    }
    JOBS[job_id]["progress"] = 1.0
    JOBS[job_id]["status"] = "completed"
