from uuid import UUID

import jwt
from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.work_item import WorkItemCreate, WorkItemResponse
from app.services.auth_service import AuthService
from app.services.work_item_service import WorkItemService


router = APIRouter(
    prefix="/projects/{project_id}/work-items",
    tags=["Work Items"],
)
work_item_service = WorkItemService()


class WorkItemStatusUpdate(BaseModel):
    status: str


class WorkItemAssignmentUpdate(BaseModel):
    assignee_id: UUID | None = None


def get_current_user_id(authorization: str = Header(...)) -> UUID:
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Bearer authorization required.")
    try:
        claims = AuthService.decode_access_token(token)
        return UUID(claims["sub"])
    except (KeyError, ValueError, jwt.PyJWTError) as exc:
        raise HTTPException(status_code=401, detail="Invalid access token.") from exc


@router.post("", response_model=WorkItemResponse, status_code=status.HTTP_201_CREATED)
def create_work_item(
    project_id: UUID,
    schema: WorkItemCreate,
    db: Session = Depends(get_db),
    current_user_id: UUID = Depends(get_current_user_id),
):
    return work_item_service.create_work_item(
        db=db,
        project_id=project_id,
        schema=schema,
        creator_id=current_user_id,
    )


@router.patch("/{item_id}/status", response_model=WorkItemResponse)
def transition_work_item_status(
    project_id: UUID,
    item_id: UUID,
    schema: WorkItemStatusUpdate,
    db: Session = Depends(get_db),
    current_user_id: UUID = Depends(get_current_user_id),
):
    return work_item_service.transition_status(
        db=db,
        item_id=item_id,
        target_status=schema.status,
        current_user_id=current_user_id,
    )


@router.patch("/{item_id}/assignment", response_model=WorkItemResponse)
def assign_work_item(
    project_id: UUID,
    item_id: UUID,
    schema: WorkItemAssignmentUpdate,
    db: Session = Depends(get_db),
    current_user_id: UUID = Depends(get_current_user_id),
):
    return work_item_service.assign_user(
        db=db,
        item_id=item_id,
        assignee_id=schema.assignee_id,
        current_user_id=current_user_id,
    )
