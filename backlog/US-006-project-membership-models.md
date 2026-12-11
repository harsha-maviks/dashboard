# US-006: Persist Projects and Project Memberships

**As a** workspace administrator,
**I want** projects and many-to-many memberships persisted,
**So that** users can be associated with project-scoped work.

## Acceptance Criteria

```gherkin
Feature: Project membership persistence

  Scenario: Create a project
    Given a project name and key are supplied
    When the project is persisted
    Then it has a UUID primary key
    And key is unique and indexed
    And optional description and UTC created_at are stored

  Scenario: Add a project member
    Given an existing user and project
    When the membership is created
    Then project_id and user_id form a composite primary key
    And member_role defaults to DEVELOPER
    And joined_at is recorded

  Scenario: Cascade delete project dependencies
    Given a project has members or dependent domain records
    When the project is deleted
    Then project members and other project-owned records are removed
```
