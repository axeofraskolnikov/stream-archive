import subprocess
import sys
import signal
import os
from fastapi import FastAPI, HTTPException, Depends, status
from backend.twitch import is_live
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from . import models, schemas

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/")
def root():
    return { "message": "test"}


@app.get("/channels/{channel_name}/status")
def get_channel_status(channel_name: str):

    live = is_live(channel_name)

    return{
        "channel": channel_name,
        "live": live
    }

@app.get("/jobs")
def get_all_jobs(db: Session = Depends(get_db)):
    
    jobs = db.query(models.Job).all()

    return jobs

@app.get("/jobs/{job_id}")
def get_job_details(job_id: int, db: Session = Depends(get_db)):

    job = db.get(models.Job, job_id)

    if job is None:
        raise HTTPException(status_code=404, detail=f"job not found")

    return job

@app.post("/jobs")
def create_job(job: schemas.JobCreate, db: Session = Depends(get_db)):

    live = is_live(job.channel_name)

    if live:
        new_job = models.Job(
            channel_name = job.channel_name,
            status = "pending"
        )
    else:
        raise HTTPException(status_code=409, detail=f"{job.channel_name} is currently offline")

    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    response = {
        "id": new_job.id,
        "channel_name": new_job.channel_name,
        "status": new_job.status
    }

    return response

@app.post("/jobs/{job_id}/start")
def start_job(job_id: int, db: Session = Depends(get_db)):

    job = db.get(models.Job, job_id)

    if job is None:
        raise HTTPException(status_code=404, detail=f"job not found")
                 
    if job.status in("recording", "cancelled", "completed"):
        raise HTTPException(status_code=409, detail=f"{job.status}")
                                                                    
    live = is_live(job.channel_name)

    if not live:

        job.status = "cancelled"
        response = {
                "status": job.status,
                "message": f"{job.channel_name} is offline"
        }   
    else:
        job.status = "recording"

        process = subprocess.Popen([sys.executable, "main.py", job.channel_name, str(job.id)])

        job.process_id = process.pid

        response = {
            "status": job.status,
            "message": f"recording has been started"
        }


    db.commit()
    db.refresh(job)

    return response

@app.post("/jobs/{job_id}/stop")
def stop_job(job_id: int, db: Session = Depends(get_db)):


    job = db.get(models.Job, job_id)

    if job is None:
        raise HTTPException(status_code=404, detail=f"job not found")

    if job.status != "recording":
        raise HTTPException(status_code=409, detail=f"the stream is not being recorded atm")

    if job.process_id is None:
        raise HTTPException(status_code=409, detail=f"No active recording process found")

    job.status = "stopped"

    os.kill(job.process_id, signal.SIGINT)


    job.process_id = None

    db.commit()
    db.refresh(job)

    return{
            "status": job.status
    }

