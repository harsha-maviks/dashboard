import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import (
    DEFAULT_WORK_ITEM_PRIORITY,
    DEFAULT_WORK_ITEM_TYPE,
    WorkItemPriority,
    WorkItemType,
)
from app.schemas.auth import UserResponse


class WorkItemCreate(BaseModel):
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


class WorkItemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = None
    item_type: WorkItemType | None = None
    priority: WorkItemPriority | None = None
    story_points: int | None = Field(default=None, ge=0, le=100)
    status_id: uuid.UUID | None = None
    assignee_id: uuid.UUID | None = None
    sprint_id: uuid.UUID | None = None
    parent_id: uuid.UUID | None = None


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
