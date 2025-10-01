"""letter_table_new_fields

Revision ID: 777667dc3f6a
Revises: 9926f20a67e0
Create Date: 2025-10-01 12:23:40.675365

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '777667dc3f6a'
down_revision: Union[str, Sequence[str], None] = '9926f20a67e0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Удаляем старый первичный ключ
    op.drop_constraint("letters_pkey", "letters", type_="primary")  # название может быть letters_pkey, проверь через \d letters

    # 2. Добавляем client_id и enabled
    op.add_column('letters', sa.Column('client_id', sa.Integer(), nullable=False))
    op.add_column('letters', sa.Column('enabled', sa.Integer(), nullable=False))

    # 3. Делаем client_id первичным ключом
    op.create_primary_key("pk_letters", "letters", ["client_id"])

    # 4. Удаляем старый id
    op.drop_column('letters', 'id')

    # 5. Меняем nullable для существующих колонок
    op.alter_column('letters', 'liable_manager_name',
                    existing_type=sa.VARCHAR(),
                    nullable=True)
    op.alter_column('letters', 'liable_manager_email',
                    existing_type=sa.VARCHAR(),
                    nullable=True)

def downgrade() -> None:
    """Downgrade schema."""
    # Восстанавливаем id
    op.add_column('letters', sa.Column('id', sa.INTEGER(), autoincrement=True, nullable=False))

    # Делаем id первичным ключом
    op.create_primary_key("pk_letters", "letters", ["id"])

    # Удаляем client_id первичный ключ
    op.drop_constraint("pk_letters", "letters", type_="primary")
    op.drop_column('letters', 'client_id')
    op.drop_column('letters', 'enabled')

    # Восстанавливаем nullable для колонок
    op.alter_column('letters', 'liable_manager_email',
                    existing_type=sa.VARCHAR(),
                    nullable=False)
    op.alter_column('letters', 'liable_manager_name',
                    existing_type=sa.VARCHAR(),
                    nullable=False)