from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI(title="Stock System Bootstrap Stub")

    @app.get("/")
    def health() -> dict[str, str]:
        return {"status": "bootstrap-stub"}

    return app
