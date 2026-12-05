from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from http import HTTPStatus

from app.routers.health import router as health_router
from app.routers.accounts import router as accounts_router

app = FastAPI()
app.include_router(health_router)
app.include_router(accounts_router)


@app.exception_handler(HTTPException)
async def handle_http_exception(request: Request, exc: HTTPException):
    title = HTTPStatus(exc.status_code).phrase
    problem = {
        "type": "about:blank",
        "title": title,
        "status": exc.status_code,
        "detail": str(exc.detail),
    }
    error_codes = {
        404: "RESOURCE_NOT_FOUND",
        409: "CONFLICT",
    }
    problem["code"] = error_codes.get(exc.status_code, "HTTP_ERROR")

    return JSONResponse(
        status_code=exc.status_code,
        content=problem,
        media_type="application/problem+json",
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError):
    is_malformed_json = any(error["type"] == "json_invalid" for error in exc.errors())
    title = "Bad Request" if is_malformed_json else "Unprocessable Content"
    status_code = 400 if is_malformed_json else 422

    problem = {
        "type": "about:blank",
        "title": title,
        "status": status_code,
        "detail": (
            "Request body contains malformed JSON."
            if is_malformed_json
            else "One or more request fields are invalid."
        ),
        "code": "MALFORMED_JSON" if is_malformed_json else "VALIDATION_ERROR",
    }

    return JSONResponse(
        status_code=status_code,
        content=problem,
        media_type="application/problem+json",
    )


@app.get("/")
def read_root():
    return {"message": "Hello, World!"}


@app.get("/about")
def read_about():
    return {
        "service": "Reliability Lab API",
        "description": "A simulated double-entry ledger API for learning backend and SRE practices.",
    }
