# US-011: Persist Work-Item Comments

**As a** project member,
**I want** comments persisted against work items,
**So that** item discussions remain available.

## Acceptance Criteria

```gherkin
Feature: Comment persistence

  Scenario: Create a comment
    Given a work item and author exist
    When a comment is persisted
    Then it has a UUID primary key
    And work_item_id, author_id, body, and created_at are stored
    And body is not null

  Scenario: Query comments by work item
    Given comments exist for a work item
    When comments are queried by work_item_id
    Then ix_comments_work_item_id supports the lookup

  Scenario: Delete work item comments
    Given a work item has comments
    When the work item is deleted
    Then comments are removed by cascade
```
