# US-013: Implement Authentication Schemas

**As a** API consumer,
**I want** strict authentication and user Pydantic schemas,
**So that** account payloads are validated consistently.

## Acceptance Criteria

```gherkin
Feature: Authentication schemas

  Scenario: Validate user creation
    Given a UserCreate payload is submitted
    When full_name or password is out of bounds
    Then HTTP 422 is returned
    And full_name is 2 to 100 characters
    And password is 8 to 64 characters

  Scenario: Validate login input
    Given a UserLogin payload is submitted
    When email or password is missing or malformed
    Then HTTP 422 is returned

  Scenario: Serialize a user
    Given a persisted user
    When UserResponse is generated
    Then id, email, full_name, role, is_active, and created_at are returned
    And ORM attributes are read through from_attributes configuration
```
