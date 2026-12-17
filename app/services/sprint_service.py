from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ScrumDomainException, SprintStateConflictException
from app.models.enums import SprintStatus
from app.models.sprint import Sprint
from app.models.work_item import WorkItem  # noqa: F401


class SprintService:
    def create_sprint(self, db: Session, project_id: UUID, schema) -> Sprint:
        sprint = Sprint(
            project_id=project_id,
            name=schema.name,
            goal=schema.goal,
            start_date=schema.start_date,
            end_date=schema.end_date,
            status=SprintStatus.PLANNED,
        )
        db.add(sprint)
        db.commit()
        db.refresh(sprint)
        return sprint

    def start_sprint(
        self, db: Session, sprint_id: UUID, project_id: UUID
    ) -> Sprint:
        active_sprint = db.execute(
            select(Sprint).where(
                Sprint.project_id == project_id,
                Sprint.status == SprintStatus.ACTIVE,
            )
        ).scalar_one_or_none()
        if active_sprint:
            raise SprintStateConflictException(
                str(sprint_id),
                "Cannot start sprint: another sprint is currently ACTIVE in this project.",
            )

        sprint = db.execute(
            select(Sprint).where(Sprint.id == sprint_id)
        ).scalar_one_or_none()
        if not sprint:
            raise ScrumDomainException(f"Sprint '{sprint_id}' not found.")
        if sprint.status != SprintStatus.PLANNED:
            raise SprintStateConflictException(
                str(sprint_id),
                f"Only PLANNED sprints can be started. Current status: '{sprint.status.value}'.",
            )

        sprint.status = SprintStatus.ACTIVE
        db.commit()
        db.refresh(sprint)
        return sprint
