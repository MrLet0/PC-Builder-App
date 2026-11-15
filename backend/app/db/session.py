from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


# Параметры подключения передаём через connect_args (см. config.database_connect_args).
engine = create_engine(
    "postgresql+psycopg://",
    connect_args=settings.database_connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass