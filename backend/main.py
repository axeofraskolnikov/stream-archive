from fastapi import FastAPI, HTTPException
from backend.twitch import is_live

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


