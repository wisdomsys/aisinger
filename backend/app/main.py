"""FastAPI application entry point for AICoverHub.

Initializes the application, registers routers, configures middleware,
and defines startup/shutdown lifecycle events.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.database import close_db, init_db
from app.api import auth, users, songs, covers, ws


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup and shutdown events.

    On startup: initializes database tables and ensures directories exist.
    On shutdown: disposes of the database engine.

    Args:
        app: The FastAPI application instance.
    """
    # Startup
    await init_db()
    yield
    # Shutdown
    await close_db()


def create_application() -> FastAPI:
    """Create and configure the FastAPI application instance.

    Sets up CORS middleware, registers all API routers, and attaches
    the lifespan handler.

    Returns:
        FastAPI: The fully configured application instance.
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=settings.app_description,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        lifespan=lifespan,
    )

    # --- CORS Middleware ---
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # --- Global Exception Handler ---
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        """Catch-all exception handler for unhandled errors."""
        return JSONResponse(
            status_code=500,
            content={
                "detail": "An unexpected error occurred.",
                "error": str(exc) if settings.debug else "Internal server error",
            },
        )

    # --- Register Routers ---
    app.include_router(auth.router, prefix=f"{settings.api_prefix}/auth", tags=["Authentication"])
    app.include_router(users.router, prefix=f"{settings.api_prefix}/users", tags=["Users"])
    app.include_router(songs.router, prefix=f"{settings.api_prefix}/songs", tags=["Songs"])
    app.include_router(covers.router, prefix=f"{settings.api_prefix}/covers", tags=["Covers"])
    app.include_router(ws.router, prefix=f"{settings.api_prefix}/ws", tags=["WebSocket"])

    return app


app = create_application()


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for load balancers and monitoring.

    Returns:
        dict: A simple status indicator.
    """
    return {"status": "ok", "service": "AICoverHub"}
