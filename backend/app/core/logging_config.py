"""Настройка журналирования приложения.

Единая точка конфигурации логов: формат, уровень, обработчики.
Вызывается один раз при старте приложения (app.main).
"""

import logging
import sys

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


def configure_logging(level: int = logging.INFO) -> None:
    """Настраивает корневой логгер и приглушает шумные сторонние логгеры."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(LOG_FORMAT))

    root = logging.getLogger()
    # Повторный вызов (например, при перезагрузке uvicorn) не должен
    # дублировать обработчики.
    if not any(isinstance(h, logging.StreamHandler) for h in root.handlers):
        root.addHandler(handler)
    root.setLevel(level)

    # Доступ к каждому запросу не нужен в логах уровня INFO.
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
