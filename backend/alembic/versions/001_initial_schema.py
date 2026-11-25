"""Initial migration: manufacturer, product, batch, scan, verdict, scan_image, label_reference

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-09-25 10:32:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = '001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'manufacturer',
        sa.Column('id', sa.String(length=64), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('api_key', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('api_key')
    )
    op.create_table(
        'product',
        sa.Column('id', sa.String(length=64), nullable=False),
        sa.Column('manufacturer_id', sa.String(length=64), nullable=False),
        sa.Column('regulatory_id', sa.String(length=128), nullable=False),
        sa.Column('display_name', sa.String(length=255), nullable=False),
        sa.Column('brand_name', sa.String(length=128), nullable=True),
        sa.Column('reference_image_url', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['manufacturer_id'], ['manufacturer.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_table(
        'batch',
        sa.Column('id', sa.String(length=64), nullable=False),
        sa.Column('manufacturer_id', sa.String(length=64), nullable=False),
        sa.Column('product_id', sa.String(length=64), nullable=False),
        sa.Column('batch_number', sa.String(length=128), nullable=False),
        sa.Column('registration_number', sa.String(length=128), nullable=True),
        sa.Column('mfg_date', sa.Date(), nullable=True),
        sa.Column('expiry_date', sa.Date(), nullable=False),
        sa.Column('status', sa.String(length=32), nullable=False),
        sa.Column('qr_payload_hash', sa.String(length=128), nullable=False),
        sa.Column('qr_payload', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['manufacturer_id'], ['manufacturer.id'], ),
        sa.ForeignKeyConstraint(['product_id'], ['product.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_table(
        'scan',
        sa.Column('id', sa.String(length=64), nullable=False),
        sa.Column('batch_id', sa.String(length=64), nullable=True),
        sa.Column('scanned_payload', sa.Text(), nullable=False),
        sa.Column('device_hash', sa.String(length=128), nullable=True),
        sa.Column('ip_address', sa.String(length=64), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['batch_id'], ['batch.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_table(
        'verdict',
        sa.Column('id', sa.String(length=64), nullable=False),
        sa.Column('scan_id', sa.String(length=64), nullable=False),
        sa.Column('status', sa.String(length=32), nullable=False),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('reason_codes', sa.JSON(), nullable=False),
        sa.Column('signal_snapshot', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['scan_id'], ['scan.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('scan_id')
    )
    op.create_table(
        'scan_image',
        sa.Column('id', sa.String(length=64), nullable=False),
        sa.Column('scan_id', sa.String(length=64), nullable=False),
        sa.Column('image_url', sa.Text(), nullable=False),
        sa.Column('image_type', sa.String(length=32), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['scan_id'], ['scan.id'], ),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    op.drop_table('scan_image')
    op.drop_table('verdict')
    op.drop_table('scan')
    op.drop_table('batch')
    op.drop_table('product')
    op.drop_table('manufacturer')
