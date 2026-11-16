from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import (
    String, DateTime, Integer, ForeignKey, func, Text, UniqueConstraint,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base

if TYPE_CHECKING:
    from app.models.user import User


class Build(Base):
    """Сборка ПК.

    Комплектующие связаны через промежуточную таблицу build_components
    (связь многие-ко-многим: сборка <-> позиции каталога).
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
    components: Mapped[List["BuildComponent"]] = relationship(
        "BuildComponent",
        back_populates="build",
        cascade="all, delete-orphan",
    )


class BuildComponent(Base):
    """Промежуточная таблица связи N:M сборки и комплектующего.

    Одна строка = одно комплектующее в сборке. component_type задаёт таблицу
    каталога, component_id — id позиции в ней. Уникальность пары
    (build_id, component_type) гарантирует, что в сборке не может быть двух
    комплектующих одного типа.
    """

    __tablename__ = "build_components"

    id: Mapped[int] = mapped_column(primary_key=True)
    build_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("builds.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    component_type: Mapped[str] = mapped_column(String(50), nullable=False)
    component_id: Mapped[int] = mapped_column(Integer, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    build: Mapped["Build"] = relationship("Build", back_populates="components")

    __table_args__ = (
        UniqueConstraint("build_id", "component_type", name="uq_build_component_type"),
        CheckConstraint(
            "component_type IN ("
            "'cpu', 'gpu', 'motherboard', 'ram', 'storage', "
            "'psu', 'case', 'air_cooler', 'aio_cooler'"
            ")",
            name="build_components_type_check",
        ),
    )
