# US-012: Persist Work-Item Attachment Metadata

**As a** project member,
**I want** uploaded file metadata persisted against work items,
**So that** attachments can be referenced without storing blobs in PostgreSQL.

## Acceptance Criteria

```gherkin
Feature: Attachment metadata persistence

  Scenario: Record an attachment
    Given a work item and uploader exist
    When attachment metadata is persisted
    Then it has a UUID primary key
    And work_item_id, uploaded_by_id, file_name, s3_url, file_size_bytes, mime_type, and uploaded_at are stored

  Scenario: Query work item attachments
    Given attachments exist
    When attachments are queried by work_item_id
    Then the work_item_id foreign-key index supports the lookup

  Scenario: Delete work item attachments
    Given a work item has attachments
    When the work item is deleted
    Then attachment rows are removed by cascade
```
