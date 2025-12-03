from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
import subprocess
import os
from ..services import loader

router = APIRouter()

class GenerateRequest(BaseModel):
    rows: int = 100000
    hospitals: int = 8
    outdir: str = '../../data_output'

@router.post('/generate-dataset')
def generate_dataset(req: GenerateRequest, background_tasks: BackgroundTasks):
    # run the generator in background via subprocess for isolation
    gen_script = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..', 'dataset-generator', 'generator.py'))
    args = ["python", gen_script, '--rows', str(req.rows), '--hospitals', str(req.hospitals), '--outdir', req.outdir]
    try:
        # Use background task to run generation
        def run_generation():
            subprocess.run(args, check=True)
        background_tasks.add_task(run_generation)
        return {"status": "started", "script": gen_script, "args": args}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class LoadRequest(BaseModel):
    outdir: str = '../../data_output'

@router.post('/load-data')
def load_data(req: LoadRequest):
    try:
        loader.load_csvs(req.outdir)
        return {"status": "loaded", "outdir": req.outdir}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
