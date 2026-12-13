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
    assert author_id_column.nullable is False
    assert body_column.nullable is False
    assert created_at_column.type.timezone is True
    assert created_at_column.nullable is False


def test_comment_work_item_lookup_index():
    from app.models.interaction import Comment

    index = next(
        (item for item in Comment.__table__.indexes
         if item.name == "ix_comments_work_item_id"),
        None,
    )
    assert index is not None
    assert [column.name for column in index.columns] == ["work_item_id"]


def test_deleting_work_item_cascades_comments():
    from app.models.interaction import Comment
    from app.models.work_item import WorkItem

    work_item_fk = next(
        iter(Comment.__table__.columns["work_item_id"].foreign_keys)
    )
    assert work_item_fk.target_fullname == "work_items.id"
    assert work_item_fk.ondelete == "CASCADE"
    assert "comments" in WorkItem.__mapper__.relationships
    comment_cascade = WorkItem.__mapper__.relationships["comments"].cascade
    assert comment_cascade.delete
    assert comment_cascade.delete_orphan
