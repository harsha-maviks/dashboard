As a backend developer,

I want a reusable useWebSocket hook,
So that React components can open and use project board connections.

Acceptance Criteria:

Gherkin
Feature: React WebSocket hook

  Scenario: Open a project board connection
    Given a project ID and token are provided
    When the hook initializes
    Then it changes status to CONNECTING
    And it opens the configured project board WebSocket URL

  Scenario: Report a connected socket
    Given a WebSocket handshake succeeds
    When the socket opens
    Then hook status becomes CONNECTED

  Scenario: Parse and deliver incoming messages
    Given the socket receives a text frame
    When the payload is valid JSON
    Then onMessageReceived is called with the parsed message

  Scenario: Ignore malformed incoming messages
    Given the socket receives malformed JSON
    When parsing fails
    Then the hook records or reports the parse failure
    And the application does not crash

  Scenario: Send an application event
    Given the socket is open
    When sendMessage is called with an event and payload
    Then the hook sends a JSON envelope containing event, project_id, and payload

  Scenario: Avoid sending without an open socket
    Given the socket is not open
    When sendMessage is called
    Then no frame is sent
    And the hook reports or logs that the socket is unavailable
