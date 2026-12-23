As a Backend developer,

I want visible connection status and verified end-to-end synchronization,
So that we can operate and diagnose real-time collaboration.

Acceptance Criteria:

Gherkin
Feature: Real-time board status and verification

  Scenario: Display connection status
    Given the board is open
    When the WebSocket status changes
    Then the UI shows CONNECTED, RECONNECTING, or a closed/disconnected state
    And the status indicator reflects the current hook status

  Scenario: Verify invalid JWT handshake
    Given a project board WebSocket URL has an invalid token
    When the connection is attempted
    Then the handshake is rejected with close code 1008

  Scenario: Verify room broadcasts
    Given two or more mock or browser sockets are connected to the same project room
    When one peer sends WORK_ITEM_MOVED
    Then the other project room peers receive the event

  Scenario: Verify cross-browser move sequence
    Given Developer A and Developer B view the same project board
    When Developer A drags a card
    Then Developer A sees the optimistic move
    And Developer B receives the board update
    And the REST request persists the move

  Scenario: Verify rollback sequence
    Given Developer A makes an optimistic move that the REST API rejects
    When the failure is processed
    Then Developer A's card reverts
    And Developer A is alerted

  Scenario: Verify target peer latency
    Given an accepted peer move is broadcast
    When measured by the end-to-end test
    Then peer UI reflection occurs in under 200 milliseconds
