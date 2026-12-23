# US-020: Test and Enforce Phase 1 Data Integrity

**As a** quality engineer,
**I want** domain constraints and database behavior tested,
**So that** invalid data cannot corrupt the Phase 1 persistence layer.

## Acceptance Criteria

```gherkin
Feature: Data integrity

  Scenario: Reject an invalid project key
    Given a project key does not match ^[A-Z]{2,10}$
    When project data is validated
    Then HTTP 422 is returned

  Scenario: Reject invalid story points
    Given story_points is outside 0 through 100
    When work-item data is validated
    Then HTTP 422 is returned

  Scenario: Reject a duplicate ticket key
    Given a generated ticket key already exists
    When ticket key generation is performed
    Then HTTP 409 is returned

  Scenario: Reject a self-parenting work item
    Given parent_id equals the work item's id
    When the relationship is validated
    Then HTTP 400 is returned

  Scenario: Reject a cross-project workflow state
    Given status_id belongs to a project different from project_id
    When the work item is created or updated
    Then HTTP 400 is returned

  Scenario: Reject an invalid sprint range
    Given start_date and end_date are supplied
    When end_date is not later than start_date
    Then HTTP 400 is returned

  Scenario: Verify ORM constraints
    Given a migrated test database is available
    When unit and integration tests create supported records
    Then unique constraints, foreign keys, defaults, relationships, and cascade actions behave as specified
```
