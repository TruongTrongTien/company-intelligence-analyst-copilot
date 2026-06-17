from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.ingestion import router as ingestion_router
from app.core.errors import ServiceError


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

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "healthy", "database": "ready", "version": "local"}

    app.include_router(ingestion_router)

    return app


app = create_app()
