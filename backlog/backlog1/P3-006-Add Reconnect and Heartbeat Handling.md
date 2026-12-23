
As a backend developer,

I want the WebSocket hook to recover from drops and stay alive,
So that board collaboration tolerates transient network interruptions.

Acceptance Criteria:

Gherkin
Feature: WebSocket reconnect and heartbeat

  Scenario: Reconnect after an unexpected socket drop
    Given the hook is connected
    When the socket closes with a code other than 1000
    Then status becomes RECONNECTING
    And a reconnect is scheduled with exponential backoff

  Scenario: Apply bounded exponential backoff
    Given automatic reconnect attempts are enabled
    When consecutive retries are scheduled
    Then delays follow 1 second, 2 seconds, 4 seconds and similar exponential progression
    And the delay does not exceed 30 seconds

  Scenario: Stop at the retry limit
    Given the configured maximum reconnect attempts has been reached
    When another unexpected closure occurs
    Then status becomes CLOSED
    And no further automatic reconnect is scheduled

  Scenario: Reset retries after connection
    Given reconnect attempts have occurred
    When the socket opens successfully
    Then status becomes CONNECTED
    And the reconnect attempt count resets

  Scenario: Send a periodic heartbeat
    Given the socket is open
    When 30 seconds elapse
    Then the hook sends a PING event

  Scenario: Clean up hook resources
    Given the hook component unmounts
    When cleanup runs
    Then heartbeat and reconnect timers are cleared
    And the socket is closed normally
