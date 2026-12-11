# US-005: Persist Users

**As a** workspace administrator,
**I want** user identities persisted with unique email addresses,
**So that** authentication and ownership can reference stable accounts.

## Acceptance Criteria

```gherkin
Feature: User persistence

  Scenario: Create a user
    Given valid identity data is supplied
    When the user is persisted
    Then it has a UUID primary key
    And email is unique and indexed
    And password_hash and full_name are stored

  Scenario: Apply user defaults
    Given no role or active status is supplied
    When the user is persisted
    Then role defaults to DEVELOPER
    And is_active defaults to true

  Scenario: Record user timestamps
    Given a user is created or updated
    When timestamps are stored
    Then created_at and updated_at are timezone-aware UTC values
```
