from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.db.session import engine
from app.core.logging_config import configure_logging, get_logger
from app.api.routes import catalog, auth, builds, compatibility, recommendations

configure_logging()
logger = get_logger(__name__)

app = FastAPI(
    title="PC Builder API",
    description="Backend для приложения PC Builder с авторизацией и проверкой совместимости",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(catalog.router)
app.include_router(auth.router)
app.include_router(builds.router)
app.include_router(compatibility.router)
app.include_router(recommendations.router)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Логирует непредвиденные ошибки и не раскрывает их клиенту.

    Клиент получает общий ответ без traceback и текста исключения
    (требование «не отображать внутренние исключения пользователю»).
    """
    logger.exception(
        "Unhandled error on %s %s", request.method, request.url.path
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )

# Фото комплектующих хранятся в БД как пути. Отдаём каталог data/assets
# по /media, чтобы относительные пути вида "cpu/123.jpg" были доступны клиенту.
MEDIA_ROOT = Path(__file__).resolve().parents[2] / "data" / "assets"
MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=MEDIA_ROOT), name="media")


@app.get("/api/v1/health", tags=["System"])
def health_check():
    return {"status": "ok", "service": "pc-builder-api", "version": "1.0.0"}


@app.get("/api/v1/health/db", tags=["System"])
def database_health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except SQLAlchemyError:
        logger.exception("Database health check failed")
        raise HTTPException(status_code=503, detail="Database connection failed")