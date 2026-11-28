"""initial schema

Revision ID: 0001_initial_schema
Revises: 
Create Date: 2026-11-28
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'incidents',
        sa.Column('id', sa.String(64), primary_key=True),
        sa.Column('title', sa.String(256), nullable=False),
        sa.Column('description', sa.Text, nullable=True),
        sa.Column('domain', sa.String(32), nullable=False),
        sa.Column('severity', sa.String(16), nullable=False),
        sa.Column('status', sa.String(32), nullable=False, server_default='OPEN'),
        sa.Column('evidence_json', sa.Text, nullable=True),
        sa.Column('root_cause', sa.Text, nullable=True),
        sa.Column('remediation_plan_json', sa.Text, nullable=True),
        sa.Column('action_executed', sa.String(128), nullable=True),
        sa.Column('verification_passed', sa.Boolean, nullable=True),
        sa.Column('detected_at', sa.DateTime, server_default=sa.func.now()),
        sa.Column('resolved_at', sa.DateTime, nullable=True),
    )

    op.create_table(
        'audit_events',
        sa.Column('id', sa.String(64), primary_key=True),
        sa.Column('event_type', sa.String(64), nullable=False),
        sa.Column('actor', sa.String(128), nullable=False),
        sa.Column('action', sa.String(128), nullable=False),
        sa.Column('status', sa.String(32), nullable=False),
        sa.Column('details_json', sa.Text, nullable=True),
        sa.Column('timestamp', sa.DateTime, server_default=sa.func.now()),
    )

    # Indexes for common query patterns
    op.create_index('ix_incidents_domain', 'incidents', ['domain'])
    op.create_index('ix_incidents_severity', 'incidents', ['severity'])
    op.create_index('ix_incidents_status', 'incidents', ['status'])
    op.create_index('ix_incidents_detected_at', 'incidents', ['detected_at'])
    op.create_index('ix_audit_events_event_type', 'audit_events', ['event_type'])
    op.create_index('ix_audit_events_actor', 'audit_events', ['actor'])


def downgrade() -> None:
    op.drop_index('ix_audit_events_actor', 'audit_events')
    op.drop_index('ix_audit_events_event_type', 'audit_events')
    op.drop_index('ix_incidents_detected_at', 'incidents')
    op.drop_index('ix_incidents_status', 'incidents')
    op.drop_index('ix_incidents_severity', 'incidents')
    op.drop_index('ix_incidents_domain', 'incidents')
    op.drop_table('audit_events')
    op.drop_table('incidents')
