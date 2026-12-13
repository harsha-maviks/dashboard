# US-003: Define Identity and Work-Domain Enums

**As a** backend developer,
**I want** typed role and work-item enums,
**So that** API and database values remain consistent.

## Acceptance Criteria

```gherkin
Feature: Identity and work-domain enums

  Scenario: Define user roles
    Given the UserRole enum is loaded
    Then ADMIN, PRODUCT_OWNER, SCRUM_MASTER, and DEVELOPER are valid
    And DEVELOPER is the default role

  Scenario: Define work item types
    Given the WorkItemType enum is loaded
    Then EPIC, STORY, TASK, and BUG are valid
    And STORY is the default type

  Scenario: Define work item priorities
    Given the WorkItemPriority enum is loaded
    Then LOW, MEDIUM, HIGH, and URGENT are valid
    And MEDIUM is the default priority
```
