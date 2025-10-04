import asyncio
import shortuuid
from sqlalchemy import or_
from pydantic import BaseModel
from typing import Optional
from redis.asyncio import Redis as RedisAsync
from redis_om import HashModel, Field, Migrator, NotFoundError, get_redis_connection
from aioredlock import Aioredlock
from telethon.tl.types import PeerUser
from settings.config import REDIS_URL, REDIS_PORT, REDIS_PASSWOARD
from settings.database import UserModel, Genders, SessionLocal, ChatHistory
from settings.client import client

redis_client = RedisAsync(
    host=REDIS_URL, 
    port=REDIS_PORT,
    db=0,
    decode_responses=True,
    password=REDIS_PASSWOARD if REDIS_PASSWOARD else None
)

redis_om_client = get_redis_connection(
    host=REDIS_URL, 
    port=REDIS_PORT,
    db=0,
    decode_responses=True,
    password=REDIS_PASSWOARD if REDIS_PASSWOARD else None
)

locker = Aioredlock([{
    "host": REDIS_URL, 
    "port": REDIS_PORT,
    "password": REDIS_PASSWOARD if REDIS_PASSWOARD else None
}])

class ChatRedisModel(HashModel):
    chat_id: str = Field(index=True, default_factory=shortuuid.uuid)
    room_for_gender: int = Field(index=True)
    user_one: int = Field(index=True)
    user_one_age: int = Field(index=True)
    peers_search: int = Field(index=True, default=0)  # 0 -> False | 1 -> True
    user_one_gender: int = Field(index=True)
    user_two: int = Field(index=True, default=-1)
    chat_started: int = Field(index=True, default=0)  # 0 -> False | 1 -> True

    class Meta:
        database = redis_om_client
        model_key_prefix = "chat"


class ChatMessageRedisModel(HashModel):
    chat_id: str = Field(index=True)
    sender: int = Field(index=True)
    geter: int = Field(index=True)
    message_in_sender_pv: int = Field(index=True)
    message_in_geter_pv: int = Field(index=True)

    class Meta:
        database = redis_om_client
        model_key_prefix = "message"


class ChatManagment:

    def __init__(self):
        
        self.__room_locker_key = f"lock:chat_model"
        Migrator().run()

    async def create_or_join_chat(
            self, 
            user: UserModel, 
            for_gender: int = Genders.ALL,
            search_peers: bool = False
        ) -> ChatRedisModel | None:

        try:

            async with await locker.lock(self.__room_locker_key, lock_timeout=2):
                
                try:

                    user_id = int(user.user_id)
                    user_gender = int(user.gender)
                    for_gender = int(for_gender) if for_gender is not None else int(Genders.ALL)

                    try:

                        user_room = ChatRedisModel.find(ChatRedisModel.user_one == user_id).first()

                        if user_room:
                            return user_room
                    
                    except:
                        pass

                    query = (
                        (ChatRedisModel.user_two == -1) &
                        (ChatRedisModel.chat_started == 0) &
                        (
                            (ChatRedisModel.room_for_gender == Genders.ALL) |
                            (ChatRedisModel.room_for_gender == user_gender)
                        ) &
                        (
                            (ChatRedisModel.user_one_gender == for_gender) |
                            (ChatRedisModel.room_for_gender == for_gender)
                        )
                    )

                    with SessionLocal() as session:
                        last_chats = session.query(ChatHistory).filter(
                            or_(ChatHistory.user_one_id == user_id, ChatHistory.user_two_id == user_id)
                        ).order_by(ChatHistory.end_chat_datetime.desc()).limit(5).all()
                        
                        if last_chats:
                            contacts_in_last_chat = [
                                last_chat.user_two_id if last_chat.user_one_id == user_id else last_chat.user_one_id for last_chat in last_chats
                            ]
                            for block_id in contacts_in_last_chat:
                                query = query & (ChatRedisModel.user_one != block_id)

                    if search_peers:
                        query = query & (ChatRedisModel.user_one_age == user.age)
                    else:
                        query = query & (
                            (ChatRedisModel.peers_search == 0) |
                            (ChatRedisModel.user_one_age == user.age)
                        )

                    room = ChatRedisModel.find(query).first()

                    if room:

                        room.user_two = user_id
                        room.chat_started = 1
                        await redis_client.persist(f":{ChatRedisModel.Meta.model_key_prefix}:{room.pk}")  #   remove expire if set
                        room = room.save()                        
                        return room
                    
                except NotFoundError:
                    pk = f"{shortuuid.uuid()}_{user_id}"

                    if search_peers:
                        room = ChatRedisModel(
                            pk=pk,
                            chat_id=shortuuid.uuid()[:8],
                            user_one=user_id,
                            user_one_gender=user_gender,
                            user_one_age=user.age,
                            peers_search=1,
                            room_for_gender=for_gender,
                        )
                    else:
                        room = ChatRedisModel(
                            pk=pk,
                            chat_id=shortuuid.uuid()[:8],
                            user_one=user_id,
                            user_one_gender=user_gender,
                            user_one_age=user.age,
                            peers_search=0,
                            room_for_gender=for_gender,
                        )
                    room = room.save()
                    room.expire(120)  # expire after 2 minute if not joined
                    return room

        except Exception as e:
            print("error: ", e.__repr__())
            return None
    
    async def create_chat_for_two(self, user_one: UserModel, user_two: UserModel) -> ChatRedisModel | None:

        try:

            find = ChatRedisModel.find(
                (ChatRedisModel.user_one == user_one.user_id) |
                (ChatRedisModel.user_one == user_two.user_id) |
                (ChatRedisModel.user_two == user_one.user_id) |
                (ChatRedisModel.user_two == user_two.user_id)
            ).first()

            if find:
                return None

        except NotFoundError:

            room = ChatRedisModel(
                chat_id=shortuuid.uuid()[:8],
                user_one=user_one.user_id,
                user_one_age=user_one.age,
                user_one_gender=user_one.gender,
                user_two=user_two.user_id,
                room_for_gender=user_two.gender,
                chat_started=1
            )
            
            return room.save()

        except Exception as e:
            print(e)
            return None
        
    async def delete_user_room(self, user_id: Optional[int] = None, chat_id: Optional[str] = None) -> bool:

        try:

            async with await locker.lock(self.__room_locker_key, lock_timeout=2):
                
                if user_id:
                    query = (
                        (ChatRedisModel.chat_started == 0) &
                        (
                            (ChatRedisModel.user_one == user_id) |
                            (ChatRedisModel.user_two == user_id)
                        )
                    )
                
                elif chat_id:
                    query = ChatRedisModel.chat_id == chat_id
                
                else:
                    return False

                room = ChatRedisModel.find(query).first()

                if room:
                    ChatRedisModel.delete(room.pk)

                    messages = await self.get_message(chat_id=room.chat_id)

                    if messages:

                        for message in messages:

                            message.expire(1800)  # delete messages after 30 minute
                
                    return True
                
        except NotFoundError:
            return True
        except Exception as e:
            print(e)
            return False
    
    async def get_room(self, chat_id: str) -> ChatRedisModel | None:

        try:

            room = ChatRedisModel.find((ChatRedisModel.chat_id == chat_id)).first()

            if room:
                return room
            
            return None
                
        except NotFoundError:
            return None
        except Exception as e:
            print(e)
            return None

    async def add_new_message(
            self, 
            chat_id: str, 
            user_sender: int, 
            user_geter: int, 
            message_id_in_sender_pv: int, 
            message_in_getter_pv: int
        ) -> ChatMessageRedisModel | None:

        try:

            new_message = ChatMessageRedisModel(
                chat_id=chat_id,
                sender=user_sender,
                geter=user_geter,
                message_in_sender_pv=message_id_in_sender_pv,
                message_in_geter_pv=message_in_getter_pv,
            )

            return new_message.save()

        except Exception as e:
            print(e)
            return None
        
    async def get_message(
            self, 
            chat_id: str,
            user_sender: Optional[int] = None, 
            user_geter: Optional[int] = None, 
            message_id_in_sender_pv: Optional[int] = None, 
            message_in_getter_pv: Optional[int] = None,
            delete_finded_messages: bool = False
        ) -> list[ChatMessageRedisModel]:

        try:
            
            query = (ChatMessageRedisModel.chat_id == chat_id)
            
            if user_sender:
                query = query & (ChatMessageRedisModel.sender == user_sender)

            if user_geter:
                query = query & (ChatMessageRedisModel.geter == user_geter)

            if message_id_in_sender_pv:
                query = query & (ChatMessageRedisModel.message_in_sender_pv == message_id_in_sender_pv)

            if message_in_getter_pv:
                query = query & (ChatMessageRedisModel.message_in_geter_pv == message_in_getter_pv)
            
            messages = ChatMessageRedisModel.find(query).all()

            if delete_finded_messages:
                for message in messages:
                    ChatMessageRedisModel.delete(message.pk)

            return messages

        except Exception as e:
            print(e)
            return []


async def start_expire_listener():

    pubsub = redis_client.pubsub()
    await pubsub.psubscribe("__keyevent@0__:expired")

    try:
        while True:
            message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
            if message:
                expired_key = message["data"]
                if isinstance(expired_key, bytes):
                    expired_key = expired_key.decode()

                try:
                    user_id = expired_key.split("_")[-1]
                    if user_id and user_id.isnumeric():

                        await client.send_message(
                            PeerUser(int(user_id)), 
                            "<b>🥲 متاسفم ولی کسی رو پیدا نکردم باهاش حرف بزنی, میتونی دوباره امتحان کنی</b>"
                        )

                except Exception as e:
                    print("Listener Error:", e)
            await asyncio.sleep(0.01)
    except asyncio.CancelledError:
        print("Listener cancelled gracefully")

client.loop.create_task(start_expire_listener())


class Parts:
    ADD_ADMIN = 0
    DELETE_ADMIN = 1
    SHOW_ADMINS = 2
    ADD_CHANNEL = 3
    DELETE_CHANNEL = 4
    SHOW_CHANNELS = 5
    SEND_TO_USER = 6
    SEND_TO_USERS = 7
    BAN_USER = 8
    UNBAN_USER = 9
    SHOW_USER_INFO = 10
    CHANGE_RULES_TEXT = 11
    CHANGE_HELP_TEXT = 12
    CHANGE_ENTERY_PRIZE = 13
    CHANGE_SUPPORT_CHANNEL = 14
    CHANGE_REFERRAL_BONUS = 15
    GET_MESSAGE = 16
    GET_MESSAGE_SEND_TO_USER = 17
    GET_GENDER = 18
    GET_AGE = 19
    GET_PROVINCE = 20
    GET_CITY = 21
    GET_NAME = 22
    GET_USERNAME = 23
    CHAT = 24
    CHANGE_NAME = 25
    CHANGE_PROFILE_IMAGE = 26
    CHANGE_CITY = 27
    CHANGE_AGE = 28
    CHANGE_GENDER = 29
    CHANGE_GPS = 30
    CHANGE_PROVINCE = 31
    ANONYMOUSE_CHAT = 32
    GET_ANONYMOUS_MESSAGE_REPLY = 33
    GET_DIRECT_MESSAGE = 34


class UserStep(BaseModel):
    step: int
    user_geted: Optional[int] = None
    provice_id: Optional[int] = None
    anonymous_code: Optional[str] = None
    chat_id: Optional[str] = None


async def set_step(
        user_id: int, 
        step: int, 
        user_geted: Optional[int] = None, 
        provice_id: Optional[int] = None, 
        anonymous_code: Optional[str] = None,
        chat_id: Optional[str] = None
    ) -> None:

    data = {
        'step': step,
    }

    if not (user_geted is None):
        data['user_geted'] = user_geted
    if not (provice_id is None):
        data['provice_id'] = provice_id
    if not (anonymous_code is None):
        data['anonymous_code'] = anonymous_code
    if not (chat_id is None):
        data['chat_id'] = chat_id
    
    await redis_client.hset(user_id, mapping=data)


async def delete_step(user_id: int) -> None:
    await redis_client.delete(user_id)


async def get_user_step(user_id: int) -> UserStep | None:
    if data := await redis_client.hgetall(user_id):
        data = {key: value for key, value in data.items()}
        return UserStep(**data)
    return None
