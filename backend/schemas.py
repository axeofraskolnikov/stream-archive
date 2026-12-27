from pydantic import BaseModel


class JobCreate(BaseModel):
    channel_name: str

class MonitorChoice(BaseModel):
    monitor: bool
