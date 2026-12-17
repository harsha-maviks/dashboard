from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import (
    ScrumDomainException,
    WorkItemNotFoundException,
)
from app.models.project import Project
from app.models.work_item import WorkItem
from app.models.workflow_state import WorkflowState
from app.services.workflow_state import WorkflowStateFactory


class WorkItemService:
    @staticmethod
    def _status_name(item: WorkItem) -> str:
        status_state = getattr(item, "status_state", None)
        if status_state is None or not getattr(status_state, "name", None):
            raise ScrumDomainException(
                f"Work item '{item.id}' has no workflow state."
            )
        return status_state.name

    def _get_next_ticket_number(self, db: Session, project_id: UUID) -> str:
        project = db.execute(
            select(Project).where(Project.id == project_id)
        ).scalar_one_or_none()
        if not project:
            raise ScrumDomainException(f"Project '{project_id}' not found.")

        total_items = db.execute(
            select(func.count(WorkItem.id)).where(WorkItem.project_id == project_id)
        ).scalar() or 0
        return f"{project.key}-{total_items + 1}"

    def create_work_item(
        self,
        db: Session,
        project_id: UUID,
        schema,
        creator_id: UUID,
    ) -> WorkItem:
        ticket_key = self._get_next_ticket_number(db, project_id)

        parent_id = getattr(schema, "parent_id", None)
        if parent_id:
            parent = db.execute(
                select(WorkItem).where(WorkItem.id == parent_id)
            ).scalar_one_or_none()
            if not parent:
                raise WorkItemNotFoundException(str(parent_id))

        item_type = getattr(
            getattr(schema, "item_type", None),
            "value",
            getattr(schema, "item_type", None),
        )
        priority = getattr(
            getattr(schema, "priority", None),
            "value",
            getattr(schema, "priority", None),
        )
        work_item = WorkItem(
            ticket_key=ticket_key,
            title=schema.title,
            description=getattr(schema, "description", None),
            item_type=item_type,
            priority=priority,
            story_points=getattr(schema, "story_points", None),
            project_id=project_id,
            sprint_id=getattr(schema, "sprint_id", None),
            assignee_id=getattr(schema, "assignee_id", None),
            parent_id=parent_id,
            reporter_id=creator_id,
            status_id=schema.status_id,
        )
        db.add(work_item)
        db.commit()
        db.refresh(work_item)
        return work_item

    def transition_status(
        self,
        db: Session,
        item_id: UUID,
        target_status: str,
        current_user_id: UUID,
    ) -> WorkItem:
        item = db.execute(
            select(WorkItem).where(WorkItem.id == item_id)
        ).scalar_one_or_none()
        if not item:
            raise WorkItemNotFoundException(str(item_id))

        children = db.execute(
            select(WorkItem).where(WorkItem.parent_id == item_id)
        ).scalars().all()
        child_statuses = [
            self._status_name(child)
            for child in children
        ]
        current_state = WorkflowStateFactory.get_state(self._status_name(item))
        current_state.validate_transition(target_status, child_statuses)

        target = db.execute(
            select(WorkflowState).where(
                WorkflowState.project_id == item.project_id,
                WorkflowState.name == target_status.upper(),
            )
        ).scalar_one_or_none()
        if not target:
            raise ScrumDomainException(
                f"Project '{item.project_id}' has no '{target_status.upper()}' workflow state."
            )

        item.status_id = target.id
        db.commit()
        db.refresh(item)
        return item

    def assign_user(
        self,
        db: Session,
        item_id: UUID,
        assignee_id: UUID | None,
        current_user_id: UUID,
    ) -> WorkItem:
        item = db.execute(
            select(WorkItem).where(WorkItem.id == item_id)
        ).scalar_one_or_none()
        if not item:
            raise WorkItemNotFoundException(str(item_id))

        item.assignee_id = assignee_id
        db.commit()
        db.refresh(item)
        return item
