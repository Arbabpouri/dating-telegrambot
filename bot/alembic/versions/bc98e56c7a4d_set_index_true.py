"""set index=True

Revision ID: bc98e56c7a4d
Revises: 2ab812e42a2d
Create Date: 2025-10-04 18:22:38.231542

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bc98e56c7a4d'
down_revision: Union[str, None] = '2ab812e42a2d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.create_index(op.f('ix_block_list_blocked_user_id'), 'block_list', ['blocked_user_id'], unique=False)
    op.create_index(op.f('ix_block_list_blocker_user_id'), 'block_list', ['blocker_user_id'], unique=False)
    op.create_index(op.f('ix_follows_followed_user_id'), 'follows', ['followed_user_id'], unique=False)
    op.create_index(op.f('ix_follows_follower_user_id'), 'follows', ['follower_user_id'], unique=False)
    op.create_index(op.f('ix_likes_liked_user_id'), 'likes', ['liked_user_id'], unique=False)
    op.create_index(op.f('ix_likes_liker_user_id'), 'likes', ['liker_user_id'], unique=False)
    op.create_index(op.f('ix_standby_mode_notifications_target_id'), 'standby_mode_notifications', ['target_id'], unique=False)
    op.create_index(op.f('ix_standby_mode_notifications_waiter_id'), 'standby_mode_notifications', ['waiter_id'], unique=False)


    op.create_index(op.f('ix_users_age'), 'users', ['age'], unique=False)
    op.create_index(op.f('ix_users_city_id'), 'users', ['city_id'], unique=False)
    op.create_index(op.f('ix_users_created_datetime'), 'users', ['created_datetime'], unique=False)
    op.create_index(op.f('ix_users_gender'), 'users', ['gender'], unique=False)
    op.create_index(op.f('ix_users_gps_x'), 'users', ['gps_x'], unique=False)
    op.create_index(op.f('ix_users_gps_y'), 'users', ['gps_y'], unique=False)
    op.create_index(op.f('ix_users_is_admin'), 'users', ['is_admin'], unique=False)
    op.create_index(op.f('ix_users_is_ban'), 'users', ['is_ban'], unique=False)
    op.create_index(op.f('ix_users_private_chat_status'), 'users', ['private_chat_status'], unique=False)
    op.create_index(op.f('ix_users_province_id'), 'users', ['province_id'], unique=False)
    op.create_index(op.f('ix_users_search_peers'), 'users', ['search_peers'], unique=False)
    op.create_index(op.f('ix_users_silent_to'), 'users', ['silent_to'], unique=False)
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=False)


def downgrade() -> None:

    op.drop_index(op.f('ix_users_username'), table_name='users')
    op.drop_index(op.f('ix_users_silent_to'), table_name='users')
    op.drop_index(op.f('ix_users_search_peers'), table_name='users')
    op.drop_index(op.f('ix_users_province_id'), table_name='users')
    op.drop_index(op.f('ix_users_private_chat_status'), table_name='users')
    op.drop_index(op.f('ix_users_is_ban'), table_name='users')
    op.drop_index(op.f('ix_users_is_admin'), table_name='users')
    op.drop_index(op.f('ix_users_gps_y'), table_name='users')
    op.drop_index(op.f('ix_users_gps_x'), table_name='users')
    op.drop_index(op.f('ix_users_gender'), table_name='users')
    op.drop_index(op.f('ix_users_created_datetime'), table_name='users')
    op.drop_index(op.f('ix_users_city_id'), table_name='users')
    op.drop_index(op.f('ix_users_age'), table_name='users')
    op.drop_index(op.f('ix_standby_mode_notifications_waiter_id'), table_name='standby_mode_notifications')
    op.drop_index(op.f('ix_standby_mode_notifications_target_id'), table_name='standby_mode_notifications')
    op.drop_index(op.f('ix_likes_liker_user_id'), table_name='likes')
    op.drop_index(op.f('ix_likes_liked_user_id'), table_name='likes')
    op.drop_index(op.f('ix_follows_follower_user_id'), table_name='follows')
    op.drop_index(op.f('ix_follows_followed_user_id'), table_name='follows')
    op.drop_index(op.f('ix_block_list_blocker_user_id'), table_name='block_list')
    op.drop_index(op.f('ix_block_list_blocked_user_id'), table_name='block_list')
