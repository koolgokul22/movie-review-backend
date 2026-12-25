"""Turn exceptions into the API's JSON error format.

Every error response has the same shape:
{"error": {"code": ..., "message": ..., "details": [...]}}
"""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from services.exceptions import ReviewNotFound

logger = logging.getLogger(__name__)

STATUS_CODES = {
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
}


def review_not_found_handler(request: Request, exc: ReviewNotFound):
    """Return a 404 response with the REVIEW_NOT_FOUND code."""
    return JSONResponse(
        status_code=404,
        content={
            "error": {"code": "REVIEW_NOT_FOUND", "message": str(exc), "details": []}
        },
    )


def request_validation_error_handler(req: Request, exc: RequestValidationError):
    """Return a 422 response listing each invalid field and its problem."""
    details = [
        {"field": ".".join(str(part) for part in err["loc"][1:]), "message": err["msg"]}
        for err in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERRORS",
                "details": details,
                "message": "Invalid Request",
            }
        },
    )


def http_error_handler(req: Request, exc: StarletteHTTPException):
    """Return the framework's own HTTP errors (such as 404 for an unknown URL) in the error format."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": STATUS_CODES.get(exc.status_code, "HTTP_ERROR"),
                "message": str(exc.detail),
                "details": [],
            },
        },
    )


def unhandled_error_handler(req: Request, exc: Exception):
    """Log an unexpected error with its traceback and return a 500 response."""
    # Records the full traceback in the server log; the client gets the short message only
    logger.exception("Unhandled error on %s %s", req.method, req.url.path, exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": f"Something went wrong {exc!s}",
                "details": [],
            }
        },
    )


def register_exception_handlers(app: FastAPI):
    """Attach every handler in this module to the app."""
    app.add_exception_handler(ReviewNotFound, review_not_found_handler)
    app.add_exception_handler(StarletteHTTPException, http_error_handler)
    app.add_exception_handler(RequestValidationError, request_validation_error_handler)
    app.add_exception_handler(Exception, unhandled_error_handler)
