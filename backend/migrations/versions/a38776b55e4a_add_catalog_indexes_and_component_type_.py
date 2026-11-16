"""add catalog indexes and component type check

Revision ID: a38776b55e4a
Revises: 2aaf264aaa66
Create Date: 2026-11-16 02:21:04.989611

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'a38776b55e4a'
down_revision: Union[str, Sequence[str], None] = '2aaf264aaa66'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Индексы под сценарии фильтрации и соединения каталога:
    # manufacturer используется в фильтрах каталога, socket — при проверке
    # совместимости CPU/материнской платы.
    op.create_index(op.f('ix_aio_cooler_manufacturer'), 'aio_cooler', ['manufacturer'], unique=False)
    op.create_index(op.f('ix_air_cooler_manufacturer'), 'air_cooler', ['manufacturer'], unique=False)
    op.create_index(op.f('ix_cpu_manufacturer'), 'cpu', ['manufacturer'], unique=False)
    op.create_index(op.f('ix_cpu_socket'), 'cpu', ['socket'], unique=False)
    op.create_index(op.f('ix_gpu_manufacturer'), 'gpu', ['manufacturer'], unique=False)
    op.create_index(op.f('ix_motherboard_manufacturer'), 'motherboard', ['manufacturer'], unique=False)
    op.create_index(op.f('ix_motherboard_socket'), 'motherboard', ['socket'], unique=False)
    op.create_index(op.f('ix_pc_case_manufacturer'), 'pc_case', ['manufacturer'], unique=False)
    op.create_index(op.f('ix_psu_manufacturer'), 'psu', ['manufacturer'], unique=False)
    op.create_index(op.f('ix_psu_wattage'), 'psu', ['wattage'], unique=False)
    op.create_index(op.f('ix_ram_manufacturer'), 'ram', ['manufacturer'], unique=False)
    op.create_index(op.f('ix_ram_type'), 'ram', ['type'], unique=False)
    op.create_index(op.f('ix_storage_category'), 'storage', ['category'], unique=False)
    op.create_index(op.f('ix_storage_manufacturer'), 'storage', ['manufacturer'], unique=False)

    # Ограничение на уровне БД: тип комплектующего только из известного набора.
    op.create_check_constraint(
        'build_components_type_check',
        'build_components',
        "component_type IN ("
        "'cpu', 'gpu', 'motherboard', 'ram', 'storage', "
        "'psu', 'case', 'air_cooler', 'aio_cooler'"
        ")",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(
        'build_components_type_check', 'build_components', type_='check'
    )
    op.drop_index(op.f('ix_storage_manufacturer'), table_name='storage')
    op.drop_index(op.f('ix_storage_category'), table_name='storage')
    op.drop_index(op.f('ix_ram_type'), table_name='ram')
    op.drop_index(op.f('ix_ram_manufacturer'), table_name='ram')
    op.drop_index(op.f('ix_psu_wattage'), table_name='psu')
    op.drop_index(op.f('ix_psu_manufacturer'), table_name='psu')
    op.drop_index(op.f('ix_pc_case_manufacturer'), table_name='pc_case')
    op.drop_index(op.f('ix_motherboard_socket'), table_name='motherboard')
    op.drop_index(op.f('ix_motherboard_manufacturer'), table_name='motherboard')
    op.drop_index(op.f('ix_gpu_manufacturer'), table_name='gpu')
    op.drop_index(op.f('ix_cpu_socket'), table_name='cpu')
    op.drop_index(op.f('ix_cpu_manufacturer'), table_name='cpu')
    op.drop_index(op.f('ix_air_cooler_manufacturer'), table_name='air_cooler')
    op.drop_index(op.f('ix_aio_cooler_manufacturer'), table_name='aio_cooler')
