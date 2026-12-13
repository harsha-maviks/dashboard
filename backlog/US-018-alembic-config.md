# US-018: Configure the Alembic Migration Pipeline

**As a** backend developer,
**I want** Alembic connected to application model metadata,
**So that** migrations can be generated and applied consistently.

## Acceptance Criteria

```gherkin
Feature: Alembic configuration

  Scenario: Configure migration metadata
    Given all ORM modules are registered
    When alembic/env.py initializes
    Then target_metadata references app.db.session.Base.metadata

  Scenario: Configure database migrations
    Given DATABASE_URL is valid
    When Alembic creates a migration engine
    Then it uses PostgreSQL connection configuration
    And migration changes run within a transaction
```
