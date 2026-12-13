# Phase 1 Backlog

These stories implement the Phase 1 low-level design: database schemas, Pydantic contracts, migrations, and data integrity rules for the Scrum Work Item Management System.

## Delivery order

1. [Create the backend package structure and dependencies](US-001-backend-package.md)
2. [Implement database session and connection pooling](US-002-database-session.md)
3. [Define identity and work-domain enums](US-003-domain-enums.md)
4. [Define sprint and workflow enums](US-004-sprint-workflow-enums.md)
5. [Persist users](US-005-user-model.md)
6. [Persist projects and project memberships](US-006-project-membership-models.md)
7. [Persist sprints](US-007-sprint-model.md)
8. [Persist workflow states](US-008-workflow-model.md)
9. [Persist work-item identity and core fields](US-009-work-item-core-model.md)
10. [Persist work-item hierarchy and assignments](US-010-work-item-relations.md)
11. [Persist work-item comments](US-011-comment-model.md)
12. [Persist work-item attachment metadata](US-012-attachment-model.md)
13. [Implement authentication schemas](US-013-auth-schemas.md)
14. [Implement project schemas](US-014-project-schemas.md)
15. [Implement sprint schemas](US-015-sprint-schemas.md)
16. [Implement work-item schemas](US-016-work-item-schemas.md)
17. [Implement interaction response schemas](US-017-interaction-schemas.md)
18. [Configure the Alembic migration pipeline](US-018-alembic-config.md)
19. [Generate and apply the initial schema migration](US-019-initial-migration.md)
20. [Test and enforce Phase 1 data integrity](US-020-data-integrity-tests.md)

## Shared technical assumptions

- Backend application: Python 3.12 FastAPI using SQLAlchemy 2.0, Pydantic 2.6, Alembic 1.13, and psycopg2-binary.
- API validation failures use Pydantic/FastAPI HTTP 422 responses unless a domain rule explicitly requires another status.
- UUID primary keys use PostgreSQL `UUID` values with UUID4 application defaults.
- Timestamps are timezone-aware and stored in UTC.
- PostgreSQL is the target database in development and AWS RDS environments.
