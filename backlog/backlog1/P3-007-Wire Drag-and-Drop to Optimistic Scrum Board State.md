As a backend developer,

I want to move work item cards on the board,
So that status changes feel immediate while the system persists them.

Acceptance Criteria:

Gherkin
Feature: Scrum board drag and drop

  Scenario: Render board columns
    Given initial work items belong to supported statuses
    When the Scrum board renders
    Then it displays To Do, In Progress, In Review, and Done columns
    And each item appears in the column matching its status

  Scenario: Complete a card move
    Given a work item is dragged to a different column and position
    When the drag ends
    Then the local item status changes optimistically
    And the item is placed at the destination position

  Scenario: Ignore an unchanged drop
    Given a work item is dropped in its same column and position
    When drag ends
    Then no optimistic status change or persistence request is required

  Scenario: Ignore drops outside a destination
    Given a drag ends without a valid destination
    When drag ends
    Then board state remains unchanged

  Scenario: Broadcast an accepted local move
    Given a card move has a source, destination, and work item ID
    When local optimistic state is applied
    Then the UI sends WORK_ITEM_MOVED with work_item_id, previous_status, new_status, and new_position

  Scenario: Render real-time connection status
    Given the useWebSocket hook has a connection status
    When the Scrum board renders
    Then the board displays the current WebSocket status
