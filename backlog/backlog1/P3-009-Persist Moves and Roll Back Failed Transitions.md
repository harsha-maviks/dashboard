As a backend developer,

I want board moves to be saved through the REST API,
So that optimistic UI updates do not become unsaved database state.

Acceptance Criteria:

Gherkin
Feature: Work item move persistence

  Scenario: Persist an optimistic move
    Given a work item has been moved locally
    When the move is submitted
    Then the frontend sends PATCH /api/v1/work-items/{id} with the new status
    And the request includes the authenticated bearer token

  Scenario: Restore state when persistence fails
    Given the optimistic move was applied
    When the REST API rejects or fails the update
    Then the work item returns to the previous status
    And the user is alerted that the update failed

  Scenario: Preserve source and destination for rollback
    Given a card is moved between columns
    When persistence succeeds or fails
    Then rollback logic uses the original source status
    And does not depend on a later peer event

  Scenario: Do not claim success before persistence
    Given persistence is still pending
    When the UI remains optimistic
    Then the board may show the local move
    And the implementation does not present the REST update as successful until the request completes

  Scenario: Database remains authoritative
    Given the REST API validates workflow constraints
    When a move is rejected
    Then the database status is not changed to the optimistic UI value
    And the UI rollback matches the failed database transition
