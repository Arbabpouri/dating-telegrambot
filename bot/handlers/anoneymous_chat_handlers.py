# region imports

import shortuuid
from telethon import Button
from telethon.types import PeerChannel, PeerUser
from telethon.events import CallbackQuery, NewMessage, StopPropagation
from telethon.custom import Message
from telethon.errors import UserBlockedError
from buttons.text_buttons import TextButtonsString, TextButtons
from buttons.inline_buttons import InlineButtons, InlineButtonsData
from buttons.commands import Commands
from functions import filters_functions as filters
from functions.step_functions import Parts, set_step, delete_step, get_user_step
from settings.config import ANONYMOUS_MEDIAS_CHANNEL
from settings.strings import (
    anonymous_url,
    anonymous_url_instagram,
    ANONYMOUS_URL_REPLY,
    ANONYMOUS_USER_NOT_FOUND,
    ERROR,
    ANONYMOUSE_SENDED_MESSAGE,
    YOU_HAVE_NEW_MESSAGE,
    ANONYMOUS_MESSAGE_NOT_FOUND,
    ANONYMOUS_MESSAGE_READED,
    SEND_REPLY,
    SEND_REPLY_MESSAGE,
    SHOW_DOWN,
)
from settings.client import client
from settings.database import SessionLocal, UserModel, AnonymousChatHistory

# endregion


# region CallbackQuery Handlers 


@client.on(CallbackQuery(func=filters.filter_show_anonymous_message))
async def show_anonymous_message(event: CallbackQuery.Event) -> None:

    try:

        chat_id = str(event.data.decode()).replace(InlineButtonsData.SHOW_ANONYMOUS_MESSAGE.decode(), '')

        with SessionLocal() as session:

            anonymous_message_info = session.query(AnonymousChatHistory).filter_by(chat_id=chat_id).first()

            if not anonymous_message_info:
                await event.edit(ANONYMOUS_MESSAGE_NOT_FOUND)
                return
            
            channel_id, message_id = anonymous_message_info.message_saved.split('/')
            anonymous_message = await client.get_messages(PeerChannel(int(channel_id)), ids=int(message_id))

            if not anonymous_message:
                await event.edit(ANONYMOUS_MESSAGE_NOT_FOUND)
                return
            
            message_in_sender_user_pv = await client.get_messages(
                PeerUser(anonymous_message_info.from_user_id), 
                ids=anonymous_message_info.message_id_in_sender_pv
            )

            if message_in_sender_user_pv:
                try:
                    await client.send_message(
                        PeerUser(anonymous_message_info.from_user_id), 
                        message=ANONYMOUS_MESSAGE_READED, 
                        reply_to=message_in_sender_user_pv
                    )
                except:
                    pass

            await event.edit(SHOW_DOWN, buttons=Button.clear())
            message = await event.respond(anonymous_message)
            await message.reply(SEND_REPLY, buttons=InlineButtons.reply_to_anonymous_message(anonymous_message_info.chat_id))

    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


@client.on(CallbackQuery(func=filters.filter_reply_anonymous_message))
async def reply_anonymous_message(event: CallbackQuery.Event) -> None:

    try:

        chat_id = str(event.data.decode()).replace(InlineButtonsData.REPLY_ANONYMOUS_MESSAGE.decode(), '')

        with SessionLocal() as session:

            anonymous_message_info = session.query(AnonymousChatHistory).filter_by(chat_id=chat_id).first()

            if not anonymous_message_info:
                await event.edit(ANONYMOUS_MESSAGE_NOT_FOUND)
                return
            
            channel_id, message_id = anonymous_message_info.message_saved.split('/')
            anonymous_message = await client.get_messages(PeerChannel(int(channel_id)), ids=int(message_id))

            if not anonymous_message:
                await event.edit(ANONYMOUS_MESSAGE_NOT_FOUND)
                return
            
            message = await event.get_message()

            await client.send_message(
                event.chat_id, 
                SEND_REPLY_MESSAGE, 
                buttons=TextButtons.CANCEL_USER,
                reply_to=message.reply_to_msg_id
            )

            await set_step(event.sender_id, Parts.GET_ANONYMOUS_MESSAGE_REPLY, anonymous_code=chat_id)

    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


# endregion

# region NewMessage Handlers


# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(incoming=True, pattern=fr"({TextButtonsString.ANONEYMOUS_LINK})", func=filters.filter_user_move))
async def get_anonymouse_link(event: Message) -> None:
    
    try:
        
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
        
            msg = await event.reply(anonymous_url(user_name=user.name, anonymous_code=user.anonymous_code), link_preview=False)
            await msg.reply(ANONYMOUS_URL_REPLY, buttons=TextButtons.START_MENU)
    
    finally:
        raise StopPropagation


# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(incoming=True, pattern=fr"(?i)^{Commands.INSTAGRAM_ANONYMOUS_LINK}$", func=filters.filter_user_move))
async def get_anonymouse_link_for_instagram(event: Message) -> None:
    
    try:
        
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
        
            await event.reply(anonymous_url_instagram(anonymous_code=user.anonymous_code), link_preview=False)
    
    finally:
        raise StopPropagation


# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(incoming=True, func=filters.filter_send_anoneymouse_message))
async def get_anonymous_message(event: Message) -> None:
    
    try:
        
        user_step = await get_user_step(event.sender_id)

        with SessionLocal() as session:

            user = session.query(UserModel).filter_by(anonymous_code=user_step.anonymous_code).first()

            if not user:

                await event.reply(ANONYMOUS_USER_NOT_FOUND, buttons=TextButtons.START_MENU)
                return

            chat_id = shortuuid.uuid()[:8]
            saved = await client.send_message(PeerChannel(ANONYMOUS_MEDIAS_CHANNEL), message=event.message)
            
            chat_info = AnonymousChatHistory(
                chat_id=chat_id,
                from_user_id=event.sender_id,
                to_user_id=user.user_id,
                message_saved=f"{ANONYMOUS_MEDIAS_CHANNEL}/{saved.id}",
                message_id_in_sender_pv=event.id
            )

            session.add(chat_info)
            session.commit()

        await client.send_message(PeerUser(user.user_id), message=YOU_HAVE_NEW_MESSAGE, buttons=InlineButtons.show_anonymouse_message(chat_id))
        await event.reply(ANONYMOUSE_SENDED_MESSAGE, buttons=TextButtons.START_MENU)

    except UserBlockedError:
        await event.reply(ANONYMOUS_USER_NOT_FOUND)

    except Exception as e:
        print(e)
        await event.reply(ERROR, buttons=TextButtons.START_MENU)
    
    finally:
        await delete_step(event.sender_id)
        raise StopPropagation


# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(incoming=True, func=filters.filter_send_anoneymouse_message_reply))
async def get_anonymous_message_reply(event: Message) -> None:
    
    try:
        
        user_step = await get_user_step(event.sender_id)

        with SessionLocal() as session:

            anonymous_message_info = session.query(AnonymousChatHistory).filter_by(chat_id=user_step.anonymous_code).first()

            if not anonymous_message_info:
                await event.reply(ANONYMOUS_MESSAGE_NOT_FOUND, buttons=TextButtons.START_MENU)
                return
            
            message_in_sender_pv = await client.get_messages(
                PeerUser(anonymous_message_info.from_user_id), 
                ids=anonymous_message_info.message_id_in_sender_pv
            )

            chat_id = shortuuid.uuid()[:8]
            saved = await client.send_message(PeerChannel(ANONYMOUS_MEDIAS_CHANNEL), message=event.message)

            chat_info = AnonymousChatHistory(
                chat_id=chat_id,
                from_user_id=event.sender_id,
                to_user_id=anonymous_message_info.from_user_id,
                message_saved=f"{ANONYMOUS_MEDIAS_CHANNEL}/{saved.id}",
                message_id_in_sender_pv=event.id
            )

            session.add(chat_info)
            session.commit()

            await client.send_message(
                PeerUser(chat_info.to_user_id),
                YOU_HAVE_NEW_MESSAGE,
                buttons=InlineButtons.show_anonymouse_message(chat_id),
                reply_to=message_in_sender_pv
            )

            await event.reply(ANONYMOUSE_SENDED_MESSAGE, buttons=TextButtons.START_MENU)

    except UserBlockedError:
        await event.reply(ANONYMOUS_USER_NOT_FOUND)

    except Exception as e:
        print(e)
        await event.reply(ERROR, buttons=TextButtons.START_MENU)
    
    finally:
        await delete_step(event.sender_id)
        raise StopPropagation


# endregion
