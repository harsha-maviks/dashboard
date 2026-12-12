import uuid

from datetime import timezone


def test_user_model_has_uuid_identity_and_required_fields():
    from app.models.user import User

    assert User.__tablename__ == "users"
    assert "id" in User.__table__.columns
    assert "email" in User.__table__.columns
    assert "password_hash" in User.__table__.columns
    assert "full_name" in User.__table__.columns

    id_column = User.__table__.columns["id"]
    email_column = User.__table__.columns["email"]

    assert id_column.primary_key
    assert id_column.default.arg.__name__ == uuid.uuid4.__name__
    assert email_column.unique
    assert email_column.index
    assert email_column.nullable is False
    assert User.__table__.columns["password_hash"].nullable is False
    assert User.__table__.columns["full_name"].nullable is False


def test_user_model_defaults_role_and_active_status():
    from app.models.enums import UserRole
    from app.models.user import User

    role_column = User.__table__.columns["role"]
    active_column = User.__table__.columns["is_active"]

    assert role_column.default.arg is UserRole.DEVELOPER
    assert role_column.nullable is False
    assert active_column.default.arg is True
    assert active_column.nullable is False


def test_user_model_records_timezone_aware_utc_timestamps():
    from app.models.user import User, utc_now

    created_at_column = User.__table__.columns["created_at"]
    updated_at_column = User.__table__.columns["updated_at"]

    assert created_at_column.type.timezone is True
    assert updated_at_column.type.timezone is True
    assert created_at_column.nullable is False
    assert updated_at_column.nullable is False
    assert created_at_column.default is not None
    assert updated_at_column.default is not None
    assert updated_at_column.onupdate is not None
    assert utc_now().tzinfo is timezone.utc
