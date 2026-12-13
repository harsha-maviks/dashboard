import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import (
    DEFAULT_WORK_ITEM_PRIORITY,
    DEFAULT_WORK_ITEM_TYPE,
    WorkItemPriority,
    WorkItemType,
)
from app.schemas.auth import UserResponse


def validate_work_item_relationships(
    project_id: uuid.UUID,
    work_item_id: uuid.UUID | None,
    parent_id: uuid.UUID | None,
    status_project_id: uuid.UUID | None = None,
) -> None:
    if work_item_id is not None and parent_id == work_item_id:
        raise ValueError("A work item cannot be its own parent")
    if status_project_id is not None and status_project_id != project_id:
        raise ValueError("The workflow state must belong to the work item's project")


class WorkItemCreate(BaseModel):
    id: uuid.UUID | None = None
    project_id: uuid.UUID
    title: str = Field(min_length=3, max_length=255)
    description: str | None = None
    item_type: WorkItemType = DEFAULT_WORK_ITEM_TYPE
    priority: WorkItemPriority = DEFAULT_WORK_ITEM_PRIORITY
    story_points: int | None = Field(default=None, ge=0, le=100)
    status_id: uuid.UUID
    assignee_id: uuid.UUID | None = None
    sprint_id: uuid.UUID | None = None
    parent_id: uuid.UUID | None = None

    @model_validator(mode="after")
    def validate_relationships(self):
        if self.id is not None and self.parent_id == self.id:
            raise ValueError("A work item cannot be its own parent")
        return self


class WorkItemUpdate(BaseModel):
    id: uuid.UUID | None = None
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = None
    item_type: WorkItemType | None = None
    priority: WorkItemPriority | None = None
    story_points: int | None = Field(default=None, ge=0, le=100)
    status_id: uuid.UUID | None = None
    assignee_id: uuid.UUID | None = None
    sprint_id: uuid.UUID | None = None
    parent_id: uuid.UUID | None = None

    @model_validator(mode="after")
    def validate_relationships(self):
        if self.id is not None and self.parent_id == self.id:
            raise ValueError("A work item cannot be its own parent")
        return self


class WorkItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    ticket_key: str
    title: str
    item_type: WorkItemType
    priority: WorkItemPriority
    story_points: int | None
    status_id: uuid.UUID
    assignee_id: uuid.UUID | None
    reporter_id: uuid.UUID
    sprint_id: uuid.UUID | None
    parent_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime


class CommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    body: str
    author: UserResponse
    created_at: datetime


class AttachmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    file_name: str
    s3_url: str
    file_size_bytes: int
    mime_type: str
    uploaded_at: datetime


class WorkItemDetailResponse(WorkItemResponse):
    assignee: UserResponse | None = None
    reporter: UserResponse
    comments: list[CommentResponse] = Field(default_factory=list)
    attachments: list[AttachmentResponse] = Field(default_factory=list)
