"""initial production schema"""
from alembic import op
import sqlalchemy as sa
revision='0001_initial'; down_revision=None; branch_labels=None; depends_on=None
def upgrade():
 op.create_table('users',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('email',sa.String(320),nullable=False),sa.Column('name',sa.String(80),nullable=False),sa.Column('password_hash',sa.String(512),nullable=False),sa.Column('created_at',sa.DateTime(timezone=True),nullable=False)); op.create_index('ix_users_email','users',['email'],unique=True)
 op.create_table('sessions',sa.Column('token_hash',sa.String(64),primary_key=True),sa.Column('user_id',sa.Integer(),sa.ForeignKey('users.id',ondelete='CASCADE'),nullable=False),sa.Column('expires_at',sa.DateTime(timezone=True),nullable=False)); op.create_index('ix_sessions_user_id','sessions',['user_id']); op.create_index('ix_sessions_expires_at','sessions',['expires_at'])
 op.create_table('entries',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('user_id',sa.Integer(),sa.ForeignKey('users.id',ondelete='CASCADE'),nullable=False),sa.Column('title',sa.String(300),nullable=False),sa.Column('content',sa.Text(),nullable=False),sa.Column('created_at',sa.DateTime(timezone=True),nullable=False),sa.Column('updated_at',sa.DateTime(timezone=True),nullable=False),sa.Column('analysis_json',sa.Text())); op.create_index('ix_entries_user_id','entries',['user_id']); op.create_index('ix_entries_updated_at','entries',['updated_at']); op.create_index('ix_entries_user_updated','entries',['user_id','updated_at'])
def downgrade(): op.drop_table('entries'); op.drop_table('sessions'); op.drop_table('users')
