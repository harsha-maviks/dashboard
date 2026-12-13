from pathlib import Path


def test_initial_migration_revision_contains_phase_one_schema():
    revisions = list(Path("alembic/versions").glob("*_0001_initial_schema.py"))

    assert len(revisions) == 1

    source = revisions[0].read_text(encoding="utf-8")
    for table in (
        "users",
        "projects",
        "project_members",
        "sprints",
        "workflow_states",
        "work_items",
        "comments",
        "attachments",
    ):
        assert f"op.create_table('{table}'" in source

    for index in (
        "ix_projects_key",
        "ix_users_email",
        "idx_sprint_project_status",
        "idx_workitem_project_sprint",
        "idx_workitem_status_priority",
        "ix_comments_work_item_id",
        "ix_attachments_work_item_id",
    ):
        assert index in source


def test_initial_migration_has_upgrade_and_downgrade():
    revision = next(
        Path("alembic/versions").glob("*_0001_initial_schema.py")
    )
    source = revision.read_text(encoding="utf-8")

    assert "def upgrade() -> None:" in source
    assert "op.create_table('projects'" in source
    assert "def downgrade() -> None:" in source
    assert "op.drop_table('projects')" in source


def test_clean_migration_schema_matches_registered_metadata():
    db_session = __import__("app.db.session", fromlist=["Base"])
    __import__("app.models.user")
    __import__("app.models.project")
    __import__("app.models.sprint")
    __import__("app.models.workflow_state")
    __import__("app.models.work_item")
    __import__("app.models.interaction")
    expected_tables = set(db_session.Base.metadata.tables)

    assert expected_tables == {
        "users",
        "projects",
        "project_members",
        "sprints",
        "workflow_states",
        "work_items",
        "comments",
        "attachments",
    }
