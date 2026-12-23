As a backend developer,

I want the board WebSocket route to authenticate JWTs and register valid users,

So that only authorized users can join a project board room.

Acceptance Criteria
Gherkin
Feature: WebSocket route authentication and registration

  Scenario: Accept a valid JWT
    Given a valid JWT is supplied in the WebSocket URL query parameter
    And the project_id is a valid UUID
    When the client requests /ws/projects/{project_id}/board
    Then the WebSocket handshake is accepted
    And the socket is registered in the matching project room

  Scenario: Reject an invalid or missing JWT
    Given the JWT is missing, expired, malformed, or invalid
    When the client requests a project board WebSocket
    Then the WebSocket is closed with policy violation code 1008
    And the socket is not registered in a project room

  Scenario: Resolve authenticated user identity
    Given a valid JWT contains a subject and optional email
    When the WebSocket route authenticates the token
    Then the user identity is available to the room lifecycle

  Scenario: Notify peers when a user joins
    Given a socket has been authenticated and registered
    When the user joins the project board
    Then peer sockets in the project room receive a USER_JOINED_BOARD event
    And the joining socket is excluded from that join notification
