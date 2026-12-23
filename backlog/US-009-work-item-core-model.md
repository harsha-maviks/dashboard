# US-009: Persist Work-Item Core Fields

**As a** delivery team member,
**I want** core work-item fields persisted,
**So that** Epics, Stories, Tasks, and Bugs can be tracked.

## Acceptance Criteria

```gherkin
Feature: Work item core persistence

  Scenario: Create a work item
    Given a project, reporter, and workflow state exist
    When the work item is persisted
    Then it has a UUID primary key and ticket_key
    And project_id, title, description, item_type, priority, and status_id are stored

  Scenario: Apply work item defaults
    Given optional values are omitted
    When the work item is persisted
    Then item_type defaults to STORY
    And priority defaults to MEDIUM
    And story_points may be null

  Scenario: Index work item lookups
    Given work items exist
    When queried by ticket key, project and sprint, or status and priority
    Then the specified ticket key and composite indexes support the lookup
```
