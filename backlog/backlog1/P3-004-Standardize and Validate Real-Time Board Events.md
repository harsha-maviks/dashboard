As a backend developer,

I want a consistent JSON realtime event contract,
So that clients and peers can process board updates predictably.

Acceptance Criteria:

Gherkin
Feature: Real-time event envelope

  Scenario: Broadcast a work item move
    Given an authenticated client sends WORK_ITEM_MOVED
    And the payload contains work_item_id, previous_status, new_status, new_position, and updated_by
    When the event is broadcast
    Then the project room peers receive an envelope containing event and project_id
    And the payload is not altered for relay purposes

  Scenario: Relay supported server and client events
    Given a connected client sends a supported realtime event
    When the route handles WORK_ITEM_MOVED or another supported board event
    Then the event is sent to peer sockets in the project room

  Scenario: Reject malformed JSON
    Given a connected client sends text that is not valid JSON
    When the route receives it
    Then the sender receives an ERROR_EVENT
    And the malformed text is not broadcast

  Scenario: Report a validation or authorization failure
    Given an event cannot be processed
    When the route sends an ERROR_EVENT
    Then the frame includes an error message
    And may include error_code and original_event_id

  Scenario: Include join and leave identity
    Given a user joins or leaves a board
    When the server emits the room presence event
    Then USER_JOINED_BOARD or USER_LEFT_BOARD identifies the user
