def test_scrum_domain_exception_preserves_message_and_details():
    from app.core.exceptions import ScrumDomainException

    exc = ScrumDomainException("domain failure", {"field": "title"})

    assert exc.message == "domain failure"
    assert exc.details == {"field": "title"}


def test_scrum_domain_exception_defaults_details_to_empty_dict():
    from app.core.exceptions import ScrumDomainException

    exc = ScrumDomainException("domain failure")

    assert exc.message == "domain failure"
    assert exc.details == {}


def test_work_item_not_found_describes_missing_item():
    from app.core.exceptions import WorkItemNotFoundException

    exc = WorkItemNotFoundException("item-123")

    assert exc.details == {"work_item_id": "item-123"}
    assert "item-123" in exc.message
