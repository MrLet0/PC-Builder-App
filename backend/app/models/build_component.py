from sqlalchemy import String, Integer, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class BuildComponent(Base):
    """Промежуточная таблица N:M между сборками и комплектующими."""
    __tablename__ = "build_components"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    build_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("builds.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    component_type: Mapped[str] = mapped_column(String(50), nullable=False)
    component_id: Mapped[int] = mapped_column(Integer, nullable=False)

    # Relationships
    build: Mapped["Build"] = relationship("Build", back_populates="components")

    __table_args__ = (
        CheckConstraint(
            component_type.in_([
                'cpu', 'gpu', 'motherboard', 'ram', 'storage',
                'psu', 'case', 'air_cooler', 'aio_cooler'
            ]),
            name='valid_component_type'
        ),
    )
