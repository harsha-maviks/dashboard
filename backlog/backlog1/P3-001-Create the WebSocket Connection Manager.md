As a backend developer,

I want an in-memory project room connection manager,
So that active board sockets can be grouped and updated safely.

Acceptance Criteria:

Gherkin
Feature: WebSocket connection rooms

  Scenario: Register a socket in a project room
    Given a project room does not contain an active socket
    When the socket is connected for that project
    Then the socket is accepted and added to the project room
    And room membership can contain multiple sockets

  Scenario: Remove a socket cleanly
    Given a socket is registered in a project room
    When the socket disconnects
    Then the socket is removed from the room
    And an empty project room is removed from the room registry

  Scenario: Broadcast to peers in the project room
    Given two or more active sockets are in the same project room
    When a JSON message is broadcast
    Then all selected peer sockets receive the message
    And a socket that is explicitly excluded does not receive it

  Scenario: Broadcast ignores stale sockets
    Given a socket in a project room can no longer receive messages
    When a broadcast is attempted
    Then the failure is logged
    And the stale socket is removed from the room

  Scenario: Room changes are serialized
    Given concurrent socket connects and disconnects occur
    When room mutations are performed
    Then room membership changes are protected with asynchronous locking