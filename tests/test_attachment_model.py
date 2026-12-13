import uuid


def test_attachment_model_stores_required_metadata():
    from app.models.interaction import Attachment

    assert Attachment.__tablename__ == "attachments"
    for field_name in (
        "id",
        "work_item_id",
        "uploaded_by_id",
        "file_name",
        "s3_url",
        "file_size_bytes",
        "mime_type",
        "uploaded_at",
    ):
        assert field_name in Attachment.__table__.columns

    id_column = Attachment.__table__.columns["id"]
    work_item_id_column = Attachment.__table__.columns["work_item_id"]
    uploaded_by_id_column = Attachment.__table__.columns["uploaded_by_id"]
    uploaded_at_column = Attachment.__table__.columns["uploaded_at"]

    assert id_column.primary_key
    assert id_column.default.arg.__name__ == uuid.uuid4.__name__
    assert work_item_id_column.nullable is False
    assert uploaded_by_id_column.nullable is False
    assert Attachment.__table__.columns["file_name"].nullable is False
    assert Attachment.__table__.columns["s3_url"].nullable is False
    assert Attachment.__table__.columns["file_size_bytes"].nullable is False
    assert Attachment.__table__.columns["mime_type"].nullable is False
    assert uploaded_at_column.type.timezone is True
    assert uploaded_at_column.nullable is False


def test_attachment_work_item_lookup_index():
    from app.models.interaction import Attachment

    index = next(
        (item for item in Attachment.__table__.indexes
         if item.name == "ix_attachments_work_item_id"),
        None,
    )
    assert index is not None
    assert [column.name for column in index.columns] == ["work_item_id"]
