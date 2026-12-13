# US-002: Implement Database Session and Connection Pooling

**As a** backend developer,
**I want** a configured SQLAlchemy engine and request-scoped session,
**So that** PostgreSQL connections are bounded and released reliably.

## Acceptance Criteria

```gherkin
Feature: Database session lifecycle

  Scenario: Use the local database default
    Given DATABASE_URL is not supplied
    When app/db/session.py initializes
    Then it uses postgresql://postgres:postgres@localhost:5432/scrum_db

  Scenario: Use a configured database URL
    Given DATABASE_URL is supplied
    When app/db/session.py initializes
    Then the configured database URL is used

  Scenario: Configure the connection pool
    Given the SQLAlchemy engine is created
    Then pool_size is 10
    And max_overflow is 20
    And pool_recycle is 1800 seconds
    And pool_pre_ping is enabled

  Scenario: Close a request database session
    Given get_db yields a SessionLocal instance
    When the FastAPI request completes
    Then the database session is closed
```
