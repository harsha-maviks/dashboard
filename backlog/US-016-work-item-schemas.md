# US-016: Implement Work-Item Schemas

**As a** API consumer,
**I want** work-item Pydantic request and response schemas,
**So that** work-item payloads and detail responses are predictable.

## Acceptance Criteria

```gherkin
Feature: Work item schemas

  Scenario: Validate work item creation
    Given a WorkItemCreate payload is submitted
    When title or story_points is invalid
    Then HTTP 422 is returned
    And title is 3 to 255 characters
    And story_points is from 0 through 100 inclusive

  Scenario: Support partial work item updates
    Given a WorkItemUpdate payload is submitted
    Then all editable fields are optional
    And item_type and priority use their domain enums

  Scenario: Serialize a work item
    Given a persisted work item
    When WorkItemResponse is generated
    Then core identity, status, assignee, reporter, sprint, and parent fields are returned
```
