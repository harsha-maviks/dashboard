from datetime import datetime, timedelta, timezone
import uuid

import pytest
from pydantic import ValidationError


def test_rejects_invalid_sprint_range():
    from app.schemas.sprint import SprintCreate

    start = datetime.now(timezone.utc)
    with pytest.raises(ValidationError):
        SprintCreate(
            project_id=uuid.uuid4(),
            name="Sprint 1",
            start_date=start,
            end_date=start,
        )
    with pytest.raises(ValidationError):
        SprintCreate(
            project_id=uuid.uuid4(),
            name="Sprint 1",
            start_date=start,
            end_date=start - timedelta(days=1),
        )


def test_rejects_duplicate_ticket_key_constraint():
    from app.models.work_item import WorkItem

    ticket_key = WorkItem.__table__.columns["ticket_key"]
    assert ticket_key.unique is True
    assert ticket_key.index is True


def test_rejects_self_parenting_work_item():
    from app.schemas.work_item import WorkItemCreate

    work_item_id = uuid.uuid4()
    with pytest.raises(ValidationError):
        WorkItemCreate(
            id=work_item_id,
            project_id=uuid.uuid4(),
            title="Valid title",
            status_id=uuid.uuid4(),
            parent_id=work_item_id,
        )


def test_rejects_cross_project_workflow_state():
    from app.schemas.work_item import validate_work_item_relationships

    project_id = uuid.uuid4()
    status_project_id = uuid.uuid4()

    with pytest.raises(
        ValueError,
        match="workflow state must belong",
    ):
        validate_work_item_relationships(
            project_id=project_id,
            work_item_id=uuid.uuid4(),
            parent_id=None,
            status_project_id=status_project_id,
        )


def test_migrated_orm_constraints_defaults_relationships_and_cascade():
    from sqlalchemy import create_engine, event
    from sqlalchemy.exc import IntegrityError
    from sqlalchemy.orm import Session

    from app.db.session import Base
    import app.models  # noqa: F401
    from app.models.enums import (
        SprintStatus,
        UserRole,
        WorkItemPriority,
        WorkItemType,
    )
    from app.models.project import Project, ProjectMember
    from app.models.sprint import Sprint
    from app.models.user import User
    from app.models.workflow_state import WorkflowState
    from app.models.work_item import WorkItem

    engine = create_engine("sqlite:///:memory:")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)

    with Session(engine) as session:
        user = User(
            email="integrity@example.com",
            password_hash="hashed",
            full_name="Integrity User",
        )
        project = Project(name="Integrity", key="INT")
        membership = ProjectMember(member_role=UserRole.DEVELOPER)
        project_member = membership
        session.add_all([user, project])
        session.flush()

        project_member.project_id = project.id
        project_member.user_id = user.id
        session.add(project_member)

        state = WorkflowState(
            project_id=project.id,
            name="Todo",
        )
        sprint = Sprint(
            project_id=project.id,
            name="Sprint Integrity",
        )
        session.add_all([state, sprint])
        session.flush()

        assert state.category.value == "TO_DO"
        assert sprint.status is SprintStatus.PLANNED

        first = WorkItem(
            project_id=project.id,
            ticket_key="INT-101",
            title="Integrity work item",
            status_id=state.id,
            reporter_id=user.id,
            sprint_id=sprint.id,
        )
        session.add(first)
        session.flush()

        assert first.item_type is WorkItemType.STORY
        assert first.priority is WorkItemPriority.MEDIUM
        session.commit()

        duplicate = WorkItem(
            project_id=project.id,
            ticket_key="INT-101",
            title="Duplicate ticket",
            status_id=state.id,
            reporter_id=user.id,
        )
        session.add(duplicate)
        with pytest.raises(IntegrityError):
            session.flush()

    with Session(engine) as session:
        project = session.query(Project).filter_by(key="INT").one()
        session.delete(project)
        session.flush()

        assert session.query(Sprint).filter_by(project_id=project.id).count() == 0
        assert session.query(WorkflowState).filter_by(project_id=project.id).count() == 0
