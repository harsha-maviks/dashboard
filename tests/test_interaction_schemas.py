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
