"""Phase 2 service-level regression entry points.

The focused Phase 2 suites live alongside their domain areas. This module
provides a concise aggregate smoke suite for their public contracts.
"""

from app.core.exceptions import InvalidStateTransitionException
from app.services.workflow_state import WorkflowStateFactory


def test_phase2_workflow_smoke():
    to_do = WorkflowStateFactory.get_state("TO_DO")
    to_do.validate_transition("IN_PROGRESS", [])

    try:
        WorkflowStateFactory.get_state("REVIEW").validate_transition(
            "TO_DO", []
        )
    except InvalidStateTransitionException:
        pass
    else:
        raise AssertionError("REVIEW to TO_DO should be rejected")
