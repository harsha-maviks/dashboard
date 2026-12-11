# US-007: Persist Sprints

**As a** Scrum Master,
**I want** sprint iterations persisted per project,
**So that** planned and active work can be grouped by iteration.

## Acceptance Criteria

```gherkin
Feature: Sprint persistence

  Scenario: Create a planned sprint
    Given a project exists
    When a sprint is created
    Then it has a UUID primary key
    And project_id, name, and status are stored
    And status defaults to PLANNED
    And goal and optional dates are nullable

  Scenario: Change sprint status
    Given a sprint exists
    When status is updated
    Then only PLANNED, ACTIVE, or COMPLETED is accepted

  Scenario: Index sprint lookups
    Given sprints exist across projects
    When sprints are queried by project and status
    Then idx_sprint_project_status supports the lookup
```
