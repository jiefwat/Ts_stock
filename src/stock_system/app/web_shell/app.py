from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI()

    @app.get("/")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
