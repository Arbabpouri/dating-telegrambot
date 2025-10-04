# region imports
import shortuuid
from datetime import datetime
from enum import IntEnum
from sqlalchemy.orm import Mapped, relationship, mapped_column, backref
from sqlalchemy import ForeignKey, Integer, DateTime, or_, BigInteger
from typing import List
from settings.database import Base
from settings.config import DEFAULT_ENTRY_PRIZE
from models.city_model import CityModel, ProvinceModel

# endregion

# region Enums

class Genders(IntEnum):
    ALL = 0
    MALE = 1
    FEMALE = 2


class WaitTypeEnum(IntEnum):
    ONLINE = 1
    CHAT_FINISHED = 2

# endregion

# region models

class ChatHistory(Base):

    __tablename__ = "chats"
    
    chat_id: Mapped[str] = mapped_column(default=shortuuid.uuid)

    user_one_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'))
    user_one: Mapped["UserModel"] = relationship(
        "UserModel", 
        foreign_keys=[user_one_id]
    )

    user_two_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'))
    user_two: Mapped["UserModel"] = relationship(
        "UserModel", 
        foreign_keys=[user_two_id]
    )

    start_chat_datetime: Mapped[datetime] = mapped_column(default=datetime.now)
    end_chat_datetime: Mapped[datetime] = mapped_column(nullable=True, default=None)


class AnonymousChatHistory(Base):

    __tablename__ = 'anoneymouse_chats_history'
    
    chat_id: Mapped[str] = mapped_column(default=shortuuid.uuid)

    from_user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False)
    from_user: Mapped["UserModel"] = relationship(
        "UserModel",
        back_populates="sended_anoneymous_messages",
        foreign_keys=[from_user_id]
    )

    to_user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False)
    to_user: Mapped["UserModel"] = relationship(
        "UserModel",
        back_populates="geted_anoneymous_messages",
        foreign_keys=[to_user_id]
    )

    message_saved: Mapped[str]

    message_id_in_sender_pv: Mapped[int]


class UserModel(Base):
    __tablename__ = "users"
    
    user_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    username: Mapped[str] = mapped_column(nullable=False, default=shortuuid.uuid, index=True)


    anonymous_code: Mapped[str] = mapped_column(default=shortuuid.uuid, nullable=False)
    sended_anoneymous_messages: Mapped[List["AnonymousChatHistory"]] = relationship(
        "AnonymousChatHistory",
        foreign_keys="[AnonymousChatHistory.from_user_id]",
        back_populates="from_user"
    )
    geted_anoneymous_messages: Mapped[List["AnonymousChatHistory"]] = relationship(
        "AnonymousChatHistory",
        foreign_keys="[AnonymousChatHistory.to_user_id]",
        back_populates="to_user"
    )
    
    last_update: Mapped[datetime] = mapped_column(default=datetime.now)
    created_datetime: Mapped[datetime] = mapped_column(default=datetime.now, index=True)

    
    profile_address: Mapped[str] = mapped_column(nullable=True, default=None)
    name: Mapped[str] = mapped_column(nullable=True, default=None)
    age: Mapped[int] = mapped_column(nullable=True, default=None, index=True)
    gender: Mapped[int] = mapped_column(nullable=True, default=None, index=True)
    profile_complete: Mapped[bool] = mapped_column(default=False)
    
    balance: Mapped[int] = mapped_column(default=DEFAULT_ENTRY_PRIZE)
    
    
    silent_to: Mapped[datetime] = mapped_column(DateTime(), default=datetime.now, index=True)
    
    
    is_admin: Mapped[bool] = mapped_column(default=False, index=True)
    is_ban: Mapped[bool] = mapped_column(default=False, index=True)
    

    referral_active: Mapped[bool] = mapped_column(nullable=True, default=None)
    invited_by: Mapped[int] = mapped_column(Integer, ForeignKey("users.user_id"), nullable=True, default=None)
    referrals: Mapped[List["UserModel"]] = relationship('UserModel', remote_side='UserModel.user_id', backref=backref('user_referrals'))    
    

    followings: Mapped[List["FollowModel"]] = relationship(
        "FollowModel", 
        foreign_keys="[FollowModel.follower_user_id]",
        back_populates="follower_user"
    )
    followers: Mapped[List["FollowModel"]] = relationship(
        "FollowModel", 
        foreign_keys="[FollowModel.followed_user_id]",
        back_populates="followed_user"
    )
    

    blockeds: Mapped[List["BlockListModel"]] = relationship(
        "BlockListModel", 
        foreign_keys="[BlockListModel.blocked_user_id]",
        back_populates="blocker_user"
    )
    blocks: Mapped[List["BlockListModel"]] = relationship(
        "BlockListModel", 
        foreign_keys="[BlockListModel.blocker_user_id]",
        back_populates="blocked_user"
    )
    

    likes: Mapped[List["LikeModel"]] = relationship(
        "LikeModel", 
        foreign_keys="[LikeModel.liker_user_id]",
        back_populates="liker_user"
    )
    likeds: Mapped[List["LikeModel"]] = relationship(
        "LikeModel", 
        foreign_keys="[LikeModel.liked_user_id]",
        back_populates="liked_user"
    )
    like_status: Mapped[bool] = mapped_column(default=True)


    chats: Mapped[List["ChatHistory"]] = relationship(
        "ChatHistory",
        primaryjoin=or_(
            user_id == ChatHistory.user_one_id,
            user_id == ChatHistory.user_two_id
        ),
        overlaps="user_one,user_two"
    )
    
    private_chat_status: Mapped[bool] = mapped_column(default=True, index=True)
    

    province_id: Mapped[int] = mapped_column(ForeignKey("provinces.id"), nullable=True, default=None, index=True)
    province: Mapped["ProvinceModel"] = relationship("ProvinceModel")

    city_id: Mapped[int] = mapped_column(ForeignKey("citys.id"), nullable=True, default=None, index=True)
    city: Mapped["CityModel"] = relationship("CityModel")
    
    gps_x: Mapped[float] = mapped_column(nullable=True, default=None, index=True)
    gps_y: Mapped[float] = mapped_column(nullable=True, default=None, index=True)

    
    search_peers: Mapped[bool] = mapped_column(default=False, index=True)

    standby_requests_sent: Mapped[List["StandbyModeNotification"]] = relationship(
        "StandbyModeNotification", 
        foreign_keys="[StandbyModeNotification.waiter_id]",
        back_populates="waiter"
    )
    standby_requests_received: Mapped[List["StandbyModeNotification"]] = relationship(
        "StandbyModeNotification", 
        foreign_keys="[StandbyModeNotification.target_id]",
        back_populates="target"
    )
    

class FollowModel(Base):
    __tablename__ = "follows"  # Fixed: removed space before table name
    follower_user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False, index=True)
    follower_user: Mapped["UserModel"] = relationship(
        "UserModel", 
        back_populates="followings",
        foreign_keys=[follower_user_id]
    )
    followed_user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False, index=True)
    followed_user: Mapped["UserModel"] = relationship(
        "UserModel", 
        back_populates="followers",
        foreign_keys=[followed_user_id]
    )


class BlockListModel(Base):
    __tablename__ = "block_list"
    blocker_user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False, index=True)
    blocker_user: Mapped["UserModel"] = relationship(
        "UserModel", 
        back_populates="blocks",
        foreign_keys=[blocker_user_id]
    )
    blocked_user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False, index=True)
    blocked_user: Mapped["UserModel"] = relationship(
        "UserModel", 
        back_populates="blockeds",
        foreign_keys=[blocked_user_id]
    )


class LikeModel(Base):
    __tablename__ = "likes"
    liker_user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False, index=True)
    liker_user: Mapped["UserModel"] = relationship(
        "UserModel", 
        back_populates="likes",
        foreign_keys=[liker_user_id]
    )
    liked_user_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False, index=True)
    liked_user: Mapped["UserModel"] = relationship(
        "UserModel", 
        back_populates="likeds",
        foreign_keys=[liked_user_id]
    )


class StandbyModeNotification(Base):

    __tablename__ = 'standby_mode_notifications'

    wait_type: Mapped[int]

    waiter_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), index=True)
    waiter: Mapped["UserModel"] = relationship(
        "UserModel", 
        back_populates="standby_requests_sent",
        foreign_keys=[waiter_id]
    )

    target_id: Mapped[int] = mapped_column(ForeignKey('users.user_id'), nullable=False, index=True)
    target: Mapped["UserModel"] = relationship(
        "UserModel", 
        back_populates="standby_requests_received",
        foreign_keys=[target_id]
    )
