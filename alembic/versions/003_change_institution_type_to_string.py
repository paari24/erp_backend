"""change institution type to string

Revision ID: 003
Revises: 002
Create Date: 2024-01-16 15:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '003'
down_revision = '002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Change type column from ENUM to String
    op.execute('ALTER TABLE institutions ALTER COLUMN type TYPE VARCHAR(50)')

    # Drop the enum type
    op.execute('DROP TYPE IF EXISTS institutiontype')


def downgrade() -> None:
    # Recreate enum type
    op.execute("CREATE TYPE institutiontype AS ENUM ('school', 'college', 'university', 'training_center', 'other')")

    # Change column back to enum
    op.execute('ALTER TABLE institutions ALTER COLUMN type TYPE institutiontype USING type::institutiontype')
