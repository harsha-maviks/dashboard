import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.db.session import Base
from app.models.enums import DEFAULT_SPRINT_STATUS, SprintStatus
from app.models.project import Project

if TYPE_CHECKING:
    from app.models.work_item import WorkItem


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Sprint(Base):
    __tablename__ = "sprints"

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
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    goal: Mapped[str | None] = mapped_column(Text, nullable=True)
    start_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    end_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    status: Mapped[SprintStatus] = mapped_column(
        SQLEnum(SprintStatus),
        default=DEFAULT_SPRINT_STATUS,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    project: Mapped["Project"] = relationship(
        "Project",
        back_populates="sprints",
    )
    work_items: Mapped[list["WorkItem"]] = relationship(
        "WorkItem",
        back_populates="sprint",
    )

    __table_args__ = (
        Index("idx_sprint_project_status", "project_id", "status"),
    )

    @validates("status")
    def validate_status(self, _key: str, value: SprintStatus | str) -> SprintStatus:
        if isinstance(value, SprintStatus):
            return value
        try:
            return SprintStatus(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "Sprint status must be one of: PLANNED, ACTIVE, COMPLETED"
            ) from exc


from app.models.workflow_state import WorkflowState  # noqa: E402,F401
from app.models.work_item import WorkItem  # noqa: E402,F401
