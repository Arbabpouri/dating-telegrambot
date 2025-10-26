# region imports
import shortuuid
import asyncio
from datetime import datetime
from telethon.events import CallbackQuery, StopPropagation
from telethon.custom import Message, Button
from telethon.tl.functions.channels import GetParticipantRequest
from telethon.types import PeerUser, PeerChannel
from telethon.errors import UserNotParticipantError, ChatAdminRequiredError, ChannelPrivateError, FloodWaitError
from settings.database import SessionLocal
from typing import Optional
from models import ChannelModel, UserModel, ConfigsModel, ProvinceModel, WaitTypeEnum
from settings.client import client
from settings.config import CREATOR_USER_ID
from settings.strings import (
    channel_deleted, 
    referral_bonus, 
    first_message_to_user, 
    get_gender,
    user_onlined_notif,
    chat_finished_notif,
    JOIN_TO_CHANNELS, 
    GET_AGE, 
    GET_PROVINCE, 
    GET_CITY, 
    GET_NAME,
)
from buttons.url_buttons import UrlButtons
from buttons.text_buttons import TextButtons
from functions.step_functions import set_step, Parts
# endregion

async def check_join(user_id: int, send_message: Optional[bool] = False, invited_by_user: int | None = None) -> bool:

    with SessionLocal() as session:
        channels = session.query(ChannelModel).all()

        if not channels:
            return True

        not_joined = []

        for channel in channels:

            try:

                await client(GetParticipantRequest(PeerChannel(channel.channel_id), PeerUser(int(user_id))))

            except UserNotParticipantError:
                not_joined.append(channel)
            
            except (ChatAdminRequiredError, ChannelPrivateError):
                try:
                    await client.send_message((CREATOR_USER_ID), message=channel_deleted(channel))
                except Exception as e:
                    print(e)
                    
                session.delete(channel)

            except Exception as e:
                print(e)
                return True
        
        session.commit()

        
        if not not_joined:
            return True

        try:
            if send_message and not_joined:
                await client.send_message(PeerUser(user_id), JOIN_TO_CHANNELS, buttons=await UrlButtons.channels_locked(not_joined, invited_user_id=invited_by_user))
        except Exception as e:
            print("error in send message for join channel : ". e)
        finally:
            return False


async def check_user(
        event: Message | CallbackQuery.Event, 
        invited_by_user_id: int | None = None, 
        send_message_for_join: Optional[bool] = True
    ) -> bool:
    
    try:
    
        with SessionLocal() as session:

            user = session.query(UserModel).filter_by(user_id=int(event.sender_id)).first()
            
            if invited_by_user_id or (user and user.invited_by):
                invited_by_user_id: UserModel = session.query(UserModel).filter_by(user_id=int(invited_by_user_id or user.invited_by)).first()
                
            if not user:
                user = UserModel(
                    user_id=int(event.sender_id),
                    username=shortuuid.uuid()[:8],
                    invited_by=invited_by_user_id.user_id if invited_by_user_id else None, 
                    referral_active=False if invited_by_user_id != None else None, 
                )
                configs = session.query(ConfigsModel).first()
                session.add(user)
                
                await client.send_message(event.sender_id, first_message_to_user(configs.referral_bonus))
            
            if user.is_ban:
                return False
            
            user.last_update = datetime.now()
            session.commit()

            if not user.gender:
                user = await event.get_sender()
                await client.send_message(event.sender_id, get_gender(user.first_name), buttons=TextButtons.GENDERS)
                await set_step(event.sender_id, Parts.GET_GENDER)
                
                raise StopPropagation
            
            elif not user.age:
                await client.send_message(event.sender_id, GET_AGE, buttons=TextButtons.ages())
                await set_step(event.sender_id, Parts.GET_AGE)
                
                raise StopPropagation
            
            elif not user.province:
                provinces = session.query(ProvinceModel).all()
                await client.send_message(event.sender_id, GET_PROVINCE, buttons=TextButtons.provinces_or_citys_items(provinces))
                await set_step(event.sender_id, Parts.GET_PROVINCE)
                
                raise StopPropagation
            
            elif not user.city:
                await client.send_message(event.sender_id, GET_CITY, buttons=TextButtons.provinces_or_citys_items(user.province.citys))
                await set_step(event.sender_id, Parts.GET_CITY)
                
                raise StopPropagation
            
            elif not user.name:
                await client.send_message(event.sender_id, GET_NAME, buttons=Button.clear())
                await set_step(event.sender_id, Parts.GET_NAME)
                
                raise StopPropagation
            
            elif user.standby_requests_received:

                for notif in user.standby_requests_received:

                    try:

                        await client.send_message(
                            PeerUser(notif.waiter_id), 
                            user_onlined_notif(user.username) if notif.wait_type == WaitTypeEnum.ONLINE else chat_finished_notif(user.username)
                        )
                        session.delete(notif)
                    except FloodWaitError as e:
                        await asyncio.sleep(e.seconds + 0.5)
                    
                    except Exception as e:
                        print(e)
                
                session.commit()

            is_joined = await check_join(user_id=event.sender_id, send_message=send_message_for_join)

            if not is_joined:
                return False
            
            elif is_joined and invited_by_user_id and not user.referral_active:
                config = session.query(ConfigsModel).first()
                user.referral_active = True
                invited_by_user_id.balance += config.referral_bonus
            
                try:
                    await client.send_message(PeerUser(invited_by_user_id.user_id), referral_bonus(event.sender_id, config.referral_bonus))
                except: pass
                session.commit()
                
            return True
        
    except Exception as e:
        print(e)
