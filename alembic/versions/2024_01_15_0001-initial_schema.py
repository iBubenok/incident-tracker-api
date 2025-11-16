"""Initial schema

Revision ID: 2024_01_15_0001
Revises:
Create Date: 2024-01-15 00:01:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '2024_01_15_0001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Создание таблицы incidents и связанных enum типов.
    """
    # Создание enum типов
    op.execute("CREATE TYPE incident_status AS ENUM ('new', 'in_progress', 'resolved', 'closed')")
    op.execute("CREATE TYPE incident_source AS ENUM ('operator', 'monitoring', 'partner')")

    # Создание таблицы incidents
    op.create_table(
        'incidents',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('status', postgresql.ENUM('new', 'in_progress', 'resolved', 'closed', name='incident_status'), nullable=False),
        sa.Column('source', postgresql.ENUM('operator', 'monitoring', 'partner', name='incident_source'), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Создание индексов для оптимизации запросов
    op.create_index(op.f('ix_incidents_status'), 'incidents', ['status'], unique=False)
    op.create_index(op.f('ix_incidents_created_at'), 'incidents', ['created_at'], unique=False)
    op.create_index(op.f('ix_incidents_source'), 'incidents', ['source'], unique=False)


def downgrade() -> None:
    """
    Откат миграции: удаление таблицы и enum типов.
    """
    # Удаление индексов
    op.drop_index(op.f('ix_incidents_source'), table_name='incidents')
    op.drop_index(op.f('ix_incidents_created_at'), table_name='incidents')
    op.drop_index(op.f('ix_incidents_status'), table_name='incidents')

    # Удаление таблицы
    op.drop_table('incidents')

    # Удаление enum типов
    op.execute("DROP TYPE incident_source")
    op.execute("DROP TYPE incident_status")
