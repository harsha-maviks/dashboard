import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SQLEnum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.db.session import Base
from app.models.enums import DEFAULT_STATE_CATEGORY, StateCategory
from app.models.project import Project

if TYPE_CHECKING:
    from app.models.work_item import WorkItem


class WorkflowState(Base):
    __tablename__ = "workflow_states"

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
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    category: Mapped[StateCategory] = mapped_column(
        SQLEnum(StateCategory),
        default=DEFAULT_STATE_CATEGORY,
        nullable=False,
    )
    position: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    project: Mapped["Project"] = relationship(
        "Project",
        back_populates="workflow_states",
    )
    work_items: Mapped[list["WorkItem"]] = relationship(
        "WorkItem",
        back_populates="status_state",
    )

    @validates("category")
    def validate_category(
        self,
        _key: str,
        value: StateCategory | str,
    ) -> StateCategory:
        if isinstance(value, StateCategory):
            return value
        try:
            return StateCategory(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "Workflow category must be one of: TO_DO, IN_PROGRESS, DONE"
            ) from exc
