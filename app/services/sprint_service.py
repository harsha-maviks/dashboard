from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ScrumDomainException, SprintStateConflictException
from app.core.exceptions import BacklogOrderConflictException
from app.models.enums import SprintStatus
from app.models.sprint import Sprint
from app.models.work_item import WorkItem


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

    def complete_sprint(
        self,
        db: Session,
        sprint_id: UUID,
        target_sprint_id: UUID | None = None,
    ) -> Sprint:
        sprint = db.execute(
            select(Sprint).where(Sprint.id == sprint_id)
        ).scalar_one_or_none()
        if not sprint or sprint.status != SprintStatus.ACTIVE:
            raise SprintStateConflictException(
                str(sprint_id),
                "Only ACTIVE sprints can be completed.",
            )

        items = db.execute(
            select(WorkItem).where(WorkItem.sprint_id == sprint_id)
        ).scalars().all()
        for item in items:
            status_state = getattr(item, "status_state", None)
            status_name = getattr(status_state, "name", "")
            if status_name.upper() != "DONE":
                item.sprint_id = target_sprint_id

        sprint.status = SprintStatus.COMPLETED
        db.commit()
        db.refresh(sprint)
        return sprint

    def reorder_backlog(
        self,
        db: Session,
        project_id: UUID,
        item_order_map: dict[UUID, int],
    ) -> None:
        positions = list(item_order_map.values())
        if not item_order_map:
            return
        if any(position < 0 for position in positions):
            raise BacklogOrderConflictException(
                "Backlog positions cannot be negative."
            )
        if len(set(positions)) != len(positions):
            raise BacklogOrderConflictException(
                "Backlog positions must be unique."
            )

        for item_id in item_order_map:
            item = db.execute(
                select(WorkItem).where(WorkItem.id == item_id)
            ).scalar_one_or_none()
            if not item or item.project_id != project_id:
                raise BacklogOrderConflictException(
                    f"Work item '{item_id}' does not belong to project '{project_id}'."
                )

        for item_id, position in item_order_map.items():
            item = db.execute(
                select(WorkItem).where(WorkItem.id == item_id)
            ).scalar_one_or_none()
            item.position = position
        db.commit()
