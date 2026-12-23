import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.enums import DEFAULT_USER_ROLE, UserRole

if TYPE_CHECKING:
    from app.models.sprint import Sprint
    from app.models.workflow_state import WorkflowState
    from app.models.work_item import WorkItem


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    key: Mapped[str] = mapped_column(
        String(10),
        unique=True,
        index=True,
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    sprints: Mapped[list["Sprint"]] = relationship(
        "Sprint",
        back_populates="project",
        cascade="all, delete-orphan",
    )
    workflow_states: Mapped[list["WorkflowState"]] = relationship(
        "WorkflowState",
        back_populates="project",
        cascade="all, delete-orphan",
    )
    work_items: Mapped[list["WorkItem"]] = relationship(
        "WorkItem",
        back_populates="project",
        cascade="all, delete-orphan",
    )


class ProjectMember(Base):
    __tablename__ = "project_members"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        primary_key=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    member_role: Mapped[UserRole] = mapped_column(
        SQLEnum(UserRole),
        default=DEFAULT_USER_ROLE,
        nullable=False,
    )
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )


from app.models.sprint import Sprint  # noqa: E402,F401
from app.models.workflow_state import WorkflowState  # noqa: E402,F401
from app.models.work_item import WorkItem  # noqa: E402,F401


from app.models.sprint import Sprint  # noqa: E402,F401
