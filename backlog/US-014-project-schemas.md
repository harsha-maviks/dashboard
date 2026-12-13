# US-014: Implement Project Schemas

**As a** API consumer,
**I want** project Pydantic request and response schemas,
**So that** project payloads are validated and serialized consistently.

## Acceptance Criteria

```gherkin
Feature: Project schemas

  Scenario: Validate project creation
    Given a ProjectCreate payload is submitted
    When name or key is invalid
    Then HTTP 422 is returned
    And name is 2 to 100 characters
    And key is 2 to 10 uppercase letters
    And key matches ^[A-Z]{2,10}$

  Scenario: Allow an optional project description
    Given description is omitted
    When ProjectCreate is validated
    Then description is null

  Scenario: Serialize a project
    Given a persisted project
    When ProjectResponse is generated
    Then id, name, key, description, and created_at are returned
```
