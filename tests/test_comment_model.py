import uuid


def test_comment_model_stores_required_fields():
    from app.models.interaction import Comment

    assert Comment.__tablename__ == "comments"
    for field_name in (
        "id",
        "work_item_id",
        "author_id",
        "body",
        "created_at",
    ):
        assert field_name in Comment.__table__.columns

    id_column = Comment.__table__.columns["id"]
    work_item_id_column = Comment.__table__.columns["work_item_id"]
    author_id_column = Comment.__table__.columns["author_id"]
    body_column = Comment.__table__.columns["body"]
    created_at_column = Comment.__table__.columns["created_at"]

    assert id_column.primary_key
    assert id_column.default.arg.__name__ == uuid.uuid4.__name__
    assert work_item_id_column.nullable is False
    assert work_item_id_column.index
    assert author_id_column.nullable is False
    assert body_column.nullable is False
    assert created_at_column.type.timezone is True
    assert created_at_column.nullable is False
