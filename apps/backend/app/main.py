from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.chat import router as chat_router
from app.api.companies import router as companies_router
from app.api.ingestion import router as ingestion_router
from app.api.schemas import HealthResponse
from app.api.traces import router as traces_router
from app.core.errors import ServiceError
from app.db.session import check_database_connection


def create_app() -> FastAPI:
    app = FastAPI(title="Company Intelligence Analyst Copilot")

    @app.exception_handler(ServiceError)
    async def service_error_handler(request: Request, exc: ServiceError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.error.status_code,
            content={
                "detail": {
                    "code": exc.error.code,
                    "message": exc.error.message,
                    **({"details": exc.error.details} if exc.error.details else {}),
                }
            },
        )

    @app.get("/api/health", response_model=HealthResponse)
    def health() -> JSONResponse | HealthResponse:
        if check_database_connection():
            return HealthResponse(
                status="healthy",
                database="ready",
                version="configured",
            )

        return JSONResponse(
            status_code=503,
            content=HealthResponse(
                status="degraded",
                database="unavailable",
                version="configured",
            ).model_dump(),
        )

    app.include_router(companies_router)
    app.include_router(chat_router)
    app.include_router(ingestion_router)
    app.include_router(traces_router)

    return app


app = create_app()
