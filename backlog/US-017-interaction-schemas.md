# US-017: Implement Interaction Response Schemas

**As a** frontend developer,
**I want** comment and attachment schemas nested in work-item details,
**So that** issue views receive complete interaction data.

## Acceptance Criteria

```gherkin
Feature: Interaction response schemas

  Scenario: Serialize a comment
    Given a persisted comment
    When CommentResponse is generated
    Then id, body, author, and created_at are returned
    And the author uses UserResponse

  Scenario: Serialize an attachment
    Given persisted attachment metadata
    When AttachmentResponse is generated
    Then id, file_name, s3_url, file_size_bytes, mime_type, and uploaded_at are returned

  Scenario: Serialize work item details
    Given a work item has comments or attachments
    When WorkItemDetailResponse is generated
    Then assignee, reporter, comments, and attachments are included
    And comments and attachments default to empty lists
```
