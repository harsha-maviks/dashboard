# US-004: Define Sprint and Workflow Enums

**As a** backend developer,
**I want** typed sprint status and workflow category enums,
**So that** sprint and board transitions use approved values.

## Acceptance Criteria

```gherkin
Feature: Sprint and workflow enums

  Scenario: Define sprint status
    Given the SprintStatus enum is loaded
    Then PLANNED, ACTIVE, and COMPLETED are valid
    And PLANNED is the default status

  Scenario: Define workflow categories
    Given the StateCategory enum is loaded
    Then TO_DO, IN_PROGRESS, and DONE are valid
    And TO_DO is the default category
```
