import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class SprintCreate(BaseModel):
    project_id: uuid.UUID
    name: str = Field(min_length=2, max_length=100)
    goal: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
