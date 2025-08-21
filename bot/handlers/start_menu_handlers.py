# region imports
from hashids import Hashids
from telethon.events import CallbackQuery, NewMessage, StopPropagation
from buttons.text_buttons import TextButtons, TextButtonsString
from buttons.url_buttons import UrlButtons
from buttons.commands import Commands
from functions.filters_functions import filter_user_move
from settings.strings import (
    CONTACT_US,
    buy_balance,
    referral_reply, 
    referral_banner, 
)
from settings.config import REFERRAL_IMAGE_ADDRESS
from settings.client import client
from settings.database import SessionLocal, UserModel, ConfigsModel

# endregion


# region NewMessage Handlers

# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.RULES}$", func=filter_user_move))
async def rules(event: CallbackQuery.Event) -> None:
    
    try:
        with SessionLocal() as session:
            configs = session.query(ConfigsModel).first()
            await event.reply(configs.rules_text, buttons=TextButtons.START_MENU)
    
    finally:
        raise StopPropagation
    

# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(pattern=fr"({TextButtonsString.CONTACT_US})", func=filter_user_move))
async def contact_us(event: CallbackQuery.Event) -> None:
    
    try:
        await event.reply(CONTACT_US, buttons=UrlButtons.CONTACT_US)
    
    finally:
        raise StopPropagation
    
    
# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(pattern=fr"({TextButtonsString.DEPOSIT_PANEL})", func=filter_user_move))
async def deposit(event: CallbackQuery.Event) -> None:
    
    try:
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            await event.reply(buy_balance(user.balance), buttons=TextButtons.START_MENU)
    
    finally:
        raise StopPropagation
    
    
# NewMessage handler, back to start menu panel
@client.on(event=NewMessage(pattern=fr"(?i)^({TextButtonsString.REFERRAL}|{Commands.REFERRAL})$", func=filter_user_move))
async def referral(event: CallbackQuery.Event) -> None:
    
    try:
    
        with SessionLocal() as session:
            configs = session.query(ConfigsModel).first()
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            hashid = Hashids()
            message = await client.send_file(entity=event.chat_id, file=REFERRAL_IMAGE_ADDRESS, caption=referral_banner(hashid.encode(event.sender_id), configs))
            await client.send_message(entity=event.chat_id, message=referral_reply(user, configs), buttons=TextButtons.START_MENU, reply_to=message)
    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# endregion
