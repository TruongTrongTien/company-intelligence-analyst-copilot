from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI(title="Company Intelligence Analyst Copilot")

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "healthy", "database": "ready", "version": "local"}

    return app


app = create_app()
