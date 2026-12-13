# US-010: Persist Work-Item Hierarchy and Assignments

**As a** delivery team member,
**I want** work-item hierarchy, assignee, reporter, and sprint relationships persisted,
**So that** each item has complete project context.

## Acceptance Criteria

```gherkin
Feature: Work item relationships

  Scenario: Assign a parent work item
    Given existing work items belong to the project
    When parent_id is set
    Then the relationship is persisted
    And deleting the parent removes dependent children by cascade

  Scenario: Assign a work item to a sprint
    Given a sprint exists
    When sprint_id is set
    Then the work item belongs to that sprint

  Scenario: Leave a work item in the backlog
    Given no sprint is selected
    When the work item is persisted
    Then sprint_id is null

  Scenario: Assign a user
    Given a valid user is selected
    When assignee_id is set
    Then the relationship is persisted
    And assignee_id becomes null when the assignee is deleted
```
