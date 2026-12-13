import uuid
from datetime import datetime, timezone


def test_comment_response_serializes_author():
    from app.models.enums import UserRole
    from app.models.work_item import WorkItem
    from app.models.interaction import Comment
    from app.models.user import User
    from app.schemas.work_item import CommentResponse

    author_id = uuid.uuid4()
    author = User(
        id=author_id,
        email="author@example.com",
        password_hash="hashed",
        full_name="Comment Author",
        role=UserRole.DEVELOPER,
        is_active=True,
        created_at=datetime.now(timezone.utc),
    )
    comment = Comment(
        id=uuid.uuid4(),
        work_item_id=uuid.uuid4(),
        author_id=author_id,
        body="Implementation complete",
        created_at=datetime.now(timezone.utc),
        author=author,
    )

    response = CommentResponse.model_validate(comment)

    assert response.id == comment.id
    assert response.body == "Implementation complete"
    assert response.author.id == author_id
    assert response.author.full_name == "Comment Author"
    assert response.created_at == comment.created_at


def test_attachment_response_serializes_metadata():
    from app.models.interaction import Attachment
    from app.models.work_item import WorkItem
    from app.schemas.work_item import AttachmentResponse

    uploaded_at = datetime.now(timezone.utc)
    attachment = Attachment(
        id=uuid.uuid4(),
        work_item_id=uuid.uuid4(),
        uploaded_by_id=uuid.uuid4(),
        file_name="requirements.pdf",
        s3_url="s3://bucket/requirements.pdf",
        file_size_bytes=2048,
        mime_type="application/pdf",
        uploaded_at=uploaded_at,
    )

    response = AttachmentResponse.model_validate(attachment)

    assert response.id == attachment.id
    assert response.file_name == "requirements.pdf"
    assert response.s3_url == "s3://bucket/requirements.pdf"
    assert response.file_size_bytes == 2048
    assert response.mime_type == "application/pdf"
    assert response.uploaded_at == uploaded_at
