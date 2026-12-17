from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    InvalidStateTransitionException,
    PermissionDeniedException,
    ScrumDomainException,
    SprintStateConflictException,
    WorkItemNotFoundException,
)


def _response(
    exc: Exception, status_code: int, error_code: str
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": error_code,
            "message": exc.message,
            "details": exc.details,
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    if getattr(app.state, "domain_exception_handlers_registered", False):
        return

    app.state.domain_exception_handlers_registered = True

    @app.exception_handler(WorkItemNotFoundException)
    async def work_item_not_found_handler(
        request: Request, exc: WorkItemNotFoundException
    ):
        return _response(exc, status.HTTP_404_NOT_FOUND, "NOT_FOUND")

    @app.exception_handler(InvalidStateTransitionException)
    async def invalid_transition_handler(
        request: Request, exc: InvalidStateTransitionException
    ):
        return _response(
            exc,
            status.HTTP_400_BAD_REQUEST,
            "INVALID_STATE_TRANSITION",
        )

    @app.exception_handler(SprintStateConflictException)
    async def sprint_conflict_handler(
        request: Request, exc: SprintStateConflictException
    ):
        return _response(
            exc,
            status.HTTP_409_CONFLICT,
            "SPRINT_STATE_CONFLICT",
        )

    @app.exception_handler(PermissionDeniedException)
    async def permission_denied_handler(
        request: Request, exc: PermissionDeniedException
    ):
        return _response(
            exc,
            status.HTTP_403_FORBIDDEN,
            "PERMISSION_DENIED",
        )

    @app.exception_handler(ScrumDomainException)
    async def generic_domain_exception_handler(
        request: Request, exc: ScrumDomainException
    ):
        return _response(
            exc,
            status.HTTP_400_BAD_REQUEST,
            "DOMAIN_ERROR",
        )
