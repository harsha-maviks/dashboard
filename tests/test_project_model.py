import uuid


def test_project_model_has_uuid_key_description_and_created_at():
    from app.models.project import Project

    assert Project.__tablename__ == "projects"

    for field_name in ("id", "name", "key", "description", "created_at"):
        assert field_name in Project.__table__.columns

    id_column = Project.__table__.columns["id"]
    key_column = Project.__table__.columns["key"]
    description_column = Project.__table__.columns["description"]
    created_at_column = Project.__table__.columns["created_at"]

    assert id_column.primary_key
    assert id_column.default.arg.__name__ == uuid.uuid4.__name__
    assert key_column.unique
    assert key_column.index
    assert key_column.nullable is False
    assert description_column.nullable is True
    assert created_at_column.type.timezone is True
    assert created_at_column.nullable is False


def test_project_member_uses_composite_key_and_user_role_default():
    from app.models.project import ProjectMember
    from app.models.enums import UserRole

    assert ProjectMember.__tablename__ == "project_members"

    project_id = ProjectMember.__table__.columns["project_id"]
    user_id = ProjectMember.__table__.columns["user_id"]
    member_role = ProjectMember.__table__.columns["member_role"]
    joined_at = ProjectMember.__table__.columns["joined_at"]

    assert project_id.primary_key
    assert user_id.primary_key
    assert member_role.default.arg is UserRole.DEVELOPER
    assert member_role.nullable is False
    assert joined_at.type.timezone is True
    assert joined_at.nullable is False


def test_project_dependencies_use_cascade_delete_foreign_keys():
    from app.models.project import ProjectMember

    for column_name in ("project_id", "user_id"):
        foreign_key = next(iter(ProjectMember.__table__.columns[column_name].foreign_keys))
        assert foreign_key.ondelete == "CASCADE"
