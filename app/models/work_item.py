import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.db.session import Base
from app.models.enums import (
    DEFAULT_WORK_ITEM_PRIORITY,
    DEFAULT_WORK_ITEM_TYPE,
    WorkItemPriority,
    WorkItemType,
)
from app.models.project import Project
from app.models.sprint import Sprint
from app.models.user import User
from app.models.workflow_state import WorkflowState


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class WorkItem(Base):
    __tablename__ = "work_items"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    ticket_key: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    item_type: Mapped[WorkItemType] = mapped_column(
        SQLEnum(WorkItemType),
        default=DEFAULT_WORK_ITEM_TYPE,
        nullable=False,
    )
    priority: Mapped[WorkItemPriority] = mapped_column(
        SQLEnum(WorkItemPriority),
        default=DEFAULT_WORK_ITEM_PRIORITY,
        nullable=False,
    )
    story_points: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("workflow_states.id"),
        nullable=False,
        index=True,
    )
    assignee_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    reporter_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
    )
    sprint_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sprints.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("work_items.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    project: Mapped["Project"] = relationship(
        "Project",
        back_populates="work_items",
    )
    sprint: Mapped["Sprint | None"] = relationship(
        "Sprint",
        back_populates="work_items",
    )
    status_state: Mapped["WorkflowState"] = relationship(
        "WorkflowState",
        back_populates="work_items",
    )
    assignee: Mapped["User | None"] = relationship(
        "User",
        foreign_keys=[assignee_id],
        back_populates="assigned_work_items",
    )
    reporter: Mapped["User"] = relationship(
        "User",
        foreign_keys=[reporter_id],
        back_populates="reported_work_items",
    )
    parent: Mapped["WorkItem | None"] = relationship(
        "WorkItem",
        remote_side=[id],
        back_populates="children",
    )
    children: Mapped[list["WorkItem"]] = relationship(
        "WorkItem",
        back_populates="parent",
        cascade="all, delete-orphan",
    )
    comments: Mapped[list["Comment"]] = relationship(
        "Comment",
        back_populates="work_item",
        cascade="all, delete-orphan",
    )
    attachments: Mapped[list["Attachment"]] = relationship(
        "Attachment",
        back_populates="work_item",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("idx_workitem_project_sprint", "project_id", "sprint_id"),
        Index("idx_workitem_status_priority", "status_id", "priority"),
    )

    @validates("parent_id")
    def validate_parent_id(
        self,
        _key: str,
        value: uuid.UUID | None,
    ) -> uuid.UUID | None:
        if value is not None and self.id is not None and value == self.id:
            raise ValueError("A work item cannot be its own parent")
        return value


from app.models.interaction import Attachment, Comment  # noqa: E402,F401
