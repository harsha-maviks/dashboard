from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    key: str = Field(min_length=2, max_length=10, pattern=r"^[A-Z]{2,10}$")
    description: str | None = None
