"""Add users, and owners for projects and tags

Revision ID: 115331f250ac
Revises: 01d3861ec88c
Create Date: 2026-12-02 13:07:26.958143

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '115331f250ac'
down_revision = '01d3861ec88c'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('users',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('email', sa.String(length=120), nullable=False),
    sa.Column('username', sa.String(length=30), nullable=False),
    sa.Column('password_hash', sa.String(length=255), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    sa.CheckConstraint('length(username) BETWEEN 1 AND 30', name=op.f('ck_users_username_length')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_users')),
    sa.UniqueConstraint('email', name=op.f('uq_users_email'))
    )

    # A placeholder owner for the rows that already exist. The "!" can never
    # match a real password hash, so nobody can log in as this user.
    op.execute(
        "INSERT INTO users (id, email, username, password_hash) "
        "VALUES (1, 'placeholder@example.com', 'placeholder', '!')"
    )

    # Projects: add the column as optional, fill it in, then make it required.
    with op.batch_alter_table('projects', schema=None) as batch_op:
        batch_op.add_column(sa.Column('user_id', sa.Integer(), nullable=True))
    op.execute("UPDATE projects SET user_id = 1")
    with op.batch_alter_table('projects', schema=None) as batch_op:
        batch_op.alter_column('user_id', existing_type=sa.Integer(), nullable=False)
        batch_op.create_foreign_key(
            op.f('fk_projects_user_id_users'), 'users', ['user_id'], ['id'],
            ondelete='CASCADE',
        )

    # Tags: the same three steps, and a new uniqueness rule.
    with op.batch_alter_table('tags', schema=None) as batch_op:
        batch_op.add_column(sa.Column('user_id', sa.Integer(), nullable=True))
    op.execute("UPDATE tags SET user_id = 1")
    with op.batch_alter_table('tags', schema=None) as batch_op:
        batch_op.alter_column('user_id', existing_type=sa.Integer(), nullable=False)
        batch_op.drop_constraint('uq_tags_name', type_='unique')
        batch_op.create_unique_constraint('uq_tags_user_id_name', ['user_id', 'name'])
        batch_op.create_foreign_key(
            op.f('fk_tags_user_id_users'), 'users', ['user_id'], ['id'],
            ondelete='CASCADE',
        )


def downgrade():
    with op.batch_alter_table('tags', schema=None) as batch_op:
        batch_op.drop_constraint('fk_tags_user_id_users', type_='foreignkey')
        batch_op.drop_constraint('uq_tags_user_id_name', type_='unique')
        batch_op.create_unique_constraint('uq_tags_name', ['name'])
        batch_op.drop_column('user_id')

    with op.batch_alter_table('projects', schema=None) as batch_op:
        batch_op.drop_constraint('fk_projects_user_id_users', type_='foreignkey')
        batch_op.drop_column('user_id')

    op.drop_table('users')
