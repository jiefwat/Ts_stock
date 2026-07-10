from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.templating import Jinja2Templates

from stock_system.app.web_shell.routes import register_routes


def create_app(base_dir: Path | str | None = None) -> FastAPI:
    app = FastAPI(title="Stock System")
    resolved_base_dir = base_dir or os.getenv("STOCK_SYSTEM_BASE_DIR") or "."
    app.state.base_dir = Path(resolved_base_dir).resolve()
    app.state.templates = Jinja2Templates(
        directory=str(Path(__file__).with_name("templates")),
    )
    register_routes(app)
    return app
