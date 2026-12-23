# US-019: Generate and Apply the Initial Schema Migration

**As a** backend developer,
**I want** the initial PostgreSQL migration generated and applied,
**So that** all environments receive the Phase 1 schema.

## Acceptance Criteria

```gherkin
Feature: Initial migration

  Scenario: Generate the initial revision
    Given all Phase 1 ORM models are complete
    When alembic revision --autogenerate -m "0001_initial_schema" runs
    Then a revision script is generated
    And it includes all Phase 1 tables and indexes

  Scenario: Apply the migration
    Given DATABASE_URL points to PostgreSQL
    When alembic upgrade head runs
    Then users, projects, project_members, sprints, workflow_states, work_items, comments, and attachments are created

  Scenario: Recreate a clean database
    Given no application tables exist
    When migrations are applied from head
    Then the resulting schema matches SQLAlchemy metadata
```
