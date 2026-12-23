# US-015: Implement Sprint Schemas

**As a** API consumer,
**I want** sprint Pydantic request and response schemas,
**So that** sprint configuration payloads are validated consistently.

## Acceptance Criteria

```gherkin
Feature: Sprint schemas

  Scenario: Validate sprint creation
    Given a SprintCreate payload is submitted
    When project_id or name is invalid
    Then HTTP 422 is returned
    And name is 2 to 100 characters

  Scenario: Support partial sprint updates
    Given a SprintUpdate payload is submitted
    Then name, goal, start_date, end_date, and status are optional
    And status uses SprintStatus

  Scenario: Serialize a sprint
    Given a persisted sprint
    When SprintResponse is generated
    Then id, project_id, name, goal, dates, status, and created_at are returned
```
