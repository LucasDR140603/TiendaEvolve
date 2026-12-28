"""price trigger

Revision ID: e91629b76ac6
Revises: 1021f90536c9
Create Date: 2026-12-28 10:37:08.703895

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e91629b76ac6'
down_revision: Union[str, Sequence[str], None] = '1021f90536c9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        CREATE FUNCTION record_price_change() RETURNS trigger AS $$
        BEGIN
            INSERT INTO product_price_history (product_id, previous_price_cents, price_cents)
            VALUES (NEW.id, OLD.price_cents, NEW.price_cents);
            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql
    """)
    op.execute(
        """
        CREATE TRIGGER trg_products_price_change
        AFTER UPDATE OF price_cents ON products
        FOR EACH ROW
        WHEN (OLD.price_cents IS DISTINCT FROM NEW.price_cents)
        EXECUTE FUNCTION record_price_change()
        """
    )
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP TRIGGER trg_products_price_change ON products")
    op.execute("DROP FUNCTION record_price_change()")
