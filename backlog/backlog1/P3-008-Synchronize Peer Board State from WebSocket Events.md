As a backend developer,
I want peer card movements to update my board,
So that I see collaborative changes without refreshing.

Acceptance Criteria
Gherkin
Feature: Peer board synchronization

  Scenario: Apply a peer work item move
    Given a peer sends WORK_ITEM_MOVED for a work item on the board
    When the event is received
    Then the matching work item status changes to new_status
    And no full board refresh is required

  Scenario: Synchronize within the target latency
    Given a peer move is broadcast successfully
    When the receiving browser processes the event
    Then the peer board reflects the move within 200 milliseconds

  Scenario: Ignore unsupported event types
    Given the hook receives an event not handled by the board
    When it is processed
    Then the board state remains unchanged

  Scenario: Process PONG without board updates
    Given the hook receives PONG
    When the hook processes the frame
    Then heartbeat response handling occurs
    And no work item state is changed

  Scenario: Preserve items not referenced by an event
    Given WORK_ITEM_MOVED references one work item
    When peer state is updated
    Then all unrelated work items retain their current state
