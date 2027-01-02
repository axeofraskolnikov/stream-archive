from datetime import datetime
from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    channel_name: Mapped[str]
    status: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now()
    )
    process_id: Mapped[int | None ] = mapped_column(nullable=True)

