from fastapi import FastAPI, HTTPException, Depends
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

@app.post("/jobs")
def create_job(job: schemas.JobCreate, db: Session = Depends(get_db)):

    live = is_live(job.channel_name)

    if not live:
        raise HTTPException(status_code=409, detail=f"{job.channel_name} is not live")

    new_job = models.Job(
        channel_name = job.channel_name,
        status = "pending"
    )

    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    return new_job
