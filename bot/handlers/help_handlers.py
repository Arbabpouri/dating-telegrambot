# region imports

from telethon.events import CallbackQuery, NewMessage, StopPropagation
from buttons.text_buttons import TextButtonsString
from buttons.url_buttons import UrlButtons
from buttons.commands import Commands
from functions.filters_functions import filter_user_move
from settings.strings import (
    HELP_CHW,
    HELP_CHAT,
    HELP_CONTACTS,
    HELP_DEL_ACCOUNT,
    HELP_DEL_MESSAGE,
    HELP_DIRECT,
    HELP_GPS,
    HELP_ONW,
    HELP_PROFILE,
    HELP_SEKE,
    HELP_SEND_CHAT
)
from settings.client import client
from settings.database import SessionLocal, ConfigsModel

# endregion


# region NewMessage Handlers

# NewMessage handler, Help menu panel
@client.on(event=NewMessage(pattern=fr"(?i)^({TextButtonsString.HELP}|{Commands.HELP})$", func=filter_user_move))
async def help(event: CallbackQuery.Event) -> None:
    
    try:
        with SessionLocal() as session:
            configs = session.query(ConfigsModel).first()
            await event.reply(configs.help_text, buttons=await UrlButtons.support_channel(configs.support_channel_url))
    
    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


# NewMessage handler, HELP_SEND_CHAT
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.HELP_SEND_CHAT}$", func=filter_user_move))
async def help_send_caht(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.reply(HELP_SEND_CHAT)
    
    finally:
        raise StopPropagation


# NewMessage handler, HELP_CHAT
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.HELP_CHAT}$", func=filter_user_move))
async def help_chat(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.reply(HELP_CHAT)
    
    finally:
        raise StopPropagation
    
    
# NewMessage handler, HELP_CHW
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.HELP_CHW}$", func=filter_user_move))
async def help_chw(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.reply(HELP_CHW)
    
    finally:
        raise StopPropagation
    
    
# NewMessage handler, HELP_CONTACTS
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.HELP_CONTACTS}$", func=filter_user_move))
async def help_contacts(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.reply(HELP_CONTACTS)
    
    finally:
        raise StopPropagation
    
    
# NewMessage handler, HELP_DEL_ACCOUNT
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.HELP_DEL_ACCOUNT}$", func=filter_user_move))
async def help_del_account(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.reply(HELP_DEL_ACCOUNT)
    
    finally:
        raise StopPropagation
    
    
# NewMessage handler, HELP_DEL_MESSAGE
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.HELP_DEL_MESSAGE}$", func=filter_user_move))
async def help_del_message(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.reply(HELP_DEL_MESSAGE)
    
    finally:
        raise StopPropagation
    
    
# NewMessage handler, HELP_DIRECT
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.HELP_DIRECT}$", func=filter_user_move))
async def help_direct(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.reply(HELP_DIRECT)
    
    finally:
        raise StopPropagation


# NewMessage handler, HELP_SEKE
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.HELP_SEKE}$", func=filter_user_move))
async def help_seke(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.reply(HELP_SEKE)
    
    finally:
        raise StopPropagation
    

# NewMessage handler, HELP_GPS
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.HELP_GPS}$", func=filter_user_move))
async def help_gps(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.reply(HELP_GPS)
    
    finally:
        raise StopPropagation
    
    
# NewMessage handler, HELP_ONW
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.HELP_ONW}$", func=filter_user_move))
async def help_onw(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.reply(HELP_ONW)
    
    finally:
        raise StopPropagation
    
    
# NewMessage handler, HELP_PROFILE
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.HELP_PROFILE}$", func=filter_user_move))
async def help_profile(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.reply(HELP_PROFILE)
    
    finally:
        raise StopPropagation

    
# endregion