from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, DateTime, Integer, ForeignKey, func, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.user import User


class Build(Base):
    """Сборка ПК.

    Одна строка таблицы = одна сборка. Комплектующие хранятся не в отдельной
    промежуточной таблице, а в колонках-ссылках на соответствующие таблицы
    каталога: по одному id на каждый тип комплектующего.
    """

    __tablename__ = "builds"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    owner_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    cpu_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("cpu.id", ondelete="SET NULL"), index=True
    )
    gpu_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("gpu.id", ondelete="SET NULL"), index=True
    )
    motherboard_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("motherboard.id", ondelete="SET NULL"), index=True
    )
    ram_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("ram.id", ondelete="SET NULL"), index=True
    )
    storage_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("storage.id", ondelete="SET NULL"), index=True
    )
    psu_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("psu.id", ondelete="SET NULL"), index=True
    )
    case_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("pc_case.id", ondelete="SET NULL"), index=True
    )
    air_cooler_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("air_cooler.id", ondelete="SET NULL"), index=True
    )
    aio_cooler_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("aio_cooler.id", ondelete="SET NULL"), index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    owner: Mapped["User"] = relationship("User", back_populates="builds")
