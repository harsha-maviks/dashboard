# US-008: Persist Workflow States

**As a** Scrum Master,
**I want** project-specific workflow states persisted,
**So that** work items can map to board columns.

## Acceptance Criteria

```gherkin
Feature: Workflow state persistence

  Scenario: Create a workflow state
    Given a project exists
    When a workflow state is created
    Then it has a UUID primary key
    And project_id, name, category, and position are stored

  Scenario: Apply workflow defaults
    Given category is omitted
    When the workflow state is persisted
    Then category defaults to TO_DO
    And position defaults to zero

  Scenario: Remove project workflow states
    Given a project has workflow states
    When the project is deleted
    Then all dependent workflow state rows are removed by cascade
```
