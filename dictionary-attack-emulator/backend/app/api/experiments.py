from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.database import crud
from app.services.experiment_service import experiment_service

router = APIRouter()

class RunExperimentPayload(BaseModel):
    suite_name: str = "A/B Defense Benchmark"
    target_username: str = "admin"
    custom_words: Optional[List[str]] = None

@router.get("/")
def list_experiments(limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    logs = crud.get_experiment_logs(db, limit=limit, offset=offset)
    return {"experiments": logs}

@router.post("/run")
async def run_experiment_suite(payload: RunExperimentPayload):
    result = await experiment_service.run_ab_matrix_suite(
        experiment_name=payload.suite_name,
        target_username=payload.target_username,
        custom_wordlist=payload.custom_words
    )
    return result

@router.get("/{experiment_id}")
def get_experiment_details(experiment_id: int, db: Session = Depends(get_db)):
    exp = crud.get_experiment_log(db, experiment_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return exp

@router.delete("/{experiment_id}")
def delete_experiment(experiment_id: int, db: Session = Depends(get_db)):
    success = crud.delete_experiment_log(db, experiment_id)
    if not success:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return {"status": "deleted", "id": experiment_id}
