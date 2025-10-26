# region imports

from telethon.events import NewMessage, CallbackQuery, StopPropagation
from telethon.custom import Message
from telethon.types import PeerChannel
from functions.step_functions import Parts, set_step, delete_step
from functions.filters_functions import (
    filter_admin_move, 
    filter_ban_user, 
    filter_unban_user, 
    filter_user_info, 
    filter_show_user_profile, 
    filter_acc_user_report, 
    filter_reject_user_report
)
from functions.step_functions import get_user_step
from buttons.inline_buttons import InlineButtons, InlineButtonsData
from settings.strings import ENTER_USER_ID, SELECT, UPDATED, USER_NOT_EXIST, REPORT_REJECTED, USER_NOT_FOUND, USER_BANED, user_informations, show_user
from settings.client import client
from settings.database import SessionLocal, UserModel, Genders
from settings.config import BOY_DEFAULT_PROFILE, GIRL_DEFAULT_PROFILE
from handlers.user_profile_handlers import user_account_info
# endregion


# region CallbackQuery Handlers

# CallbackQuery handler, show user panel for ban, unban and more
@client.on(event=CallbackQuery(data=InlineButtonsData.USER_SETTING_PANEL, func=filter_admin_move))
async def user_panel(event: CallbackQuery.Event) -> None:
    
    try:
    
        await event.edit(SELECT, buttons=InlineButtons.USER_SETTING)
    
    finally:
        raise StopPropagation


# CallbackQuery handler, set step for add channels
@client.on(event=CallbackQuery(data=InlineButtonsData.BAN_USER, func=filter_admin_move))
async def ban_user_set_step(event: CallbackQuery.Event) -> None:
    
    try:
    
        await set_step(user_id=event.sender_id, step=Parts.BAN_USER)
        await event.edit(ENTER_USER_ID, buttons=InlineButtons.CANCEL_ADMIN)
    
    finally:
        raise StopPropagation


# CallbackQuery handler, set step for add channels
@client.on(event=CallbackQuery(data=InlineButtonsData.UNBAN_USER, func=filter_admin_move))
async def unban_user_set_step(event: CallbackQuery.Event) -> None:
    
    try:
    
        await set_step(user_id=event.sender_id, step=Parts.UNBAN_USER)
        await event.edit(ENTER_USER_ID, buttons=InlineButtons.CANCEL_ADMIN)
    
    finally:
        raise StopPropagation

    
# CallbackQuery handler, set step for add channels
@client.on(event=CallbackQuery(data=InlineButtonsData.SHOW_USER_INFO, func=filter_admin_move))
async def show_user_info_set_step(event: CallbackQuery.Event) -> None:
    
    try:
    
        await set_step(user_id=event.sender_id, step=Parts.SHOW_USER_INFO)
        await event.edit(ENTER_USER_ID, buttons=InlineButtons.CANCEL_ADMIN)
    
    finally:
        raise StopPropagation


# CallbackQuery handler, set step for add channels
@client.on(event=CallbackQuery(func=filter_show_user_profile))
async def show_user_profile(event: CallbackQuery.Event) -> None:
    try:

        user_id = str(event.data.decode()).split('_')[-1]
        if not user_id.isdigit():
            return
        
        user_id = int(user_id)
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=user_id).first()

            if not user:
                await event.answer(USER_NOT_FOUND)
                await event.delete()
                return
                        
            me = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            if me.user_id == user.user_id:
                try:
                    await user_account_info(event=event)
                except: pass
                return

            user_step = await get_user_step(user.user_id)
            is_chating = True if user_step and user_step.step == Parts.CHAT else False

            if user.profile_address in (BOY_DEFAULT_PROFILE, GIRL_DEFAULT_PROFILE):

                profile = user.profile_address
            
            else:

                channel, post_id = user.profile_address.split('/')
                get_profile = await client.get_messages(
                    PeerChannel(int(channel)),
                    ids=int(post_id)
                )

                if get_profile and get_profile.media and get_profile.media.photo:
                    profile = get_profile.media
                
                else:

                    user.profile_address = BOY_DEFAULT_PROFILE if user.gender == Genders.MALE else GIRL_DEFAULT_PROFILE
                    profile = user.profile_address
                    session.commit()
                        
            await client.send_file(
                event.sender_id,
                file=profile,
                caption=show_user(user=user, user_self=me, is_chating=is_chating),
                buttons=InlineButtons.show_user(user, me, is_chating)
            )

    except Exception as e:
        print(e)
    finally:
        raise StopPropagation
    

@client.on(event=CallbackQuery(func=filter_acc_user_report))
async def acc_user_report(event: CallbackQuery.Event) -> None:
    try:
        
        user_id = str(event.data.decode()).split('_')[-1]
        if not user_id.isdigit():
            return
        user_id = int(user_id)

        with SessionLocal() as session:

            user = session.query(UserModel).filter_by(user_id=user_id).first()

            if not user:
                await event.answer(USER_NOT_FOUND)
                await event.delete()
                return
            
            user.is_ban = True
            session.commit()
            
            await event.answer(USER_BANED)
            await event.delete()

    except Exception as e:
        print(e)
    finally:
        raise StopPropagation
    

@client.on(event=CallbackQuery(func=filter_reject_user_report))
async def reject_user_report(event: CallbackQuery.Event) -> None:
    try:
        
        await event.answer(REPORT_REJECTED)
        await event.delete()

    except Exception as e:
        print(e)
    finally:
        raise StopPropagation
    







# endregion


# region NewMessage Handlers

# NewMessage handler, Ban user
@client.on(event=NewMessage(pattern=r"^[0-9]*$", func=filter_ban_user))
async def ban_user_from_bot(event: Message) -> None:
    
    try:
    
        user = int(event.message.message)
        
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=user).first()
            
            if user:
                user.is_ban = True
                session.commit()
                await event.reply(UPDATED, buttons=InlineButtons.USER_SETTING)
                await delete_step(user_id=event.sender_id)
            
            else:
                await event.reply(USER_NOT_EXIST, buttons=InlineButtons.CANCEL_ADMIN)
        
    finally:
        raise StopPropagation


# NewMessage handler, UnBan user
@client.on(event=NewMessage(pattern=r"^[0-9]*$", func=filter_unban_user))
async def unban_user_from_bot(event: Message) -> None:
    
    try:
    
        user = int(event.message.message)
        
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=user).first()
            
            if user:
                user.is_ban = False
                session.commit()
                await event.reply(UPDATED, buttons=InlineButtons.USER_SETTING)
                await delete_step(user_id=event.sender_id)
            
            else:
                await event.reply(USER_NOT_EXIST, buttons=InlineButtons.CANCEL_ADMIN)
        
    finally:
        raise StopPropagation
    
    
# NewMessage handler, show user info
@client.on(event=NewMessage(pattern=r"^[0-9]*$", func=filter_user_info))
async def get_user_info(event: Message) -> None:
    
    try:
    
        user = int(event.message.message)
        
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=user).first()
            
            if user:
                
                await client.send_file(event.sender_id, file=user.profile_address, caption=user_informations(user), buttons=InlineButtons.USER_SETTING)
                await delete_step(user_id=event.sender_id)
            
            else:
                await event.reply(USER_NOT_EXIST, buttons=InlineButtons.CANCEL_ADMIN)
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation



# endregion