As a backend developer,

I want the WebSocket route to maintain connection lifecycle and heartbeat behavior,
So that connections remain usable and are cleaned up correctly.

Acceptance Criteria:

Gherkin
Feature: WebSocket lifecycle

  Scenario: Receive client events while connected
    Given an authenticated socket is registered in a project room
    When the client sends a text event
    Then the route processes the event envelope
    And peers in the same project room receive applicable broadcast events

  Scenario: Respond to a client ping
    Given an authenticated socket is connected
    When the client sends an event of type PING
    Then the server sends a PONG event to that socket
    And the PING event is not broadcast to peers

  Scenario: Clean up on normal disconnect
    Given an authenticated socket is connected
    When the client disconnects
    Then the socket is removed from the project room
    And peer sockets receive a USER_LEFT_BOARD event

  Scenario: Handle heartbeat server behavior
    Given the React heartbeat policy sends PING every 30 seconds
    When the backend receives PING
    Then PONG is returned over the active connection

  Scenario: Do not leak disconnected room state
    Given the final socket leaves a project room
    When disconnect processing completes
    Then the project room is removed
