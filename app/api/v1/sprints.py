from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.sprint import SprintCreate, SprintResponse
from app.services.sprint_service import SprintService


router = APIRouter(
    prefix="/projects/{project_id}/sprints",
    tags=["Sprints"],
)
sprint_service = SprintService()


class SprintCompletionRequest(BaseModel):
    target_sprint_id: UUID | None = None


class BacklogReorderRequest(BaseModel):
    item_positions: dict[UUID, int]


@router.post("", response_model=SprintResponse, status_code=201)
def create_sprint(
    project_id: UUID,
    schema: SprintCreate,
    db: Session = Depends(get_db),
):
    return sprint_service.create_sprint(
        db=db,
        project_id=project_id,
        schema=schema,
    )


@router.post("/{sprint_id}/start", response_model=SprintResponse)
def start_sprint(
    project_id: UUID,
    sprint_id: UUID,
    db: Session = Depends(get_db),
):
    return sprint_service.start_sprint(
        db=db,
        sprint_id=sprint_id,
        project_id=project_id,
    )


@router.post("/{sprint_id}/complete", response_model=SprintResponse)
def complete_sprint(
    project_id: UUID,
    sprint_id: UUID,
    schema: SprintCompletionRequest,
    db: Session = Depends(get_db),
):
    return sprint_service.complete_sprint(
        db=db,
        sprint_id=sprint_id,
        target_sprint_id=schema.target_sprint_id,
    )


@router.put("/backlog/order")
def reorder_backlog(
    project_id: UUID,
    schema: BacklogReorderRequest,
    db: Session = Depends(get_db),
):
    sprint_service.reorder_backlog(
        db=db,
        project_id=project_id,
        item_order_map=schema.item_positions,
    )
    return {"status": "ok"}
