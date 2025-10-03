# region imports
from datetime import datetime
from sqlalchemy import func
from telethon.events import CallbackQuery, StopPropagation
from buttons.inline_buttons import InlineButtonsData, InlineButtons
from settings.strings import bot_stats
from functions.filters_functions import filter_admin_move
from settings.client import client
from settings.database import SessionLocal, UserModel, ChannelModel, Genders

# endregion


# region CallbackQuery Handlers

# CallbackQuery handler, show bot stats
@client.on(event=CallbackQuery(data=InlineButtonsData.BOT_STATS, func=filter_admin_move))
async def bot_status(event: CallbackQuery.Event) -> None:
    
    try:
        today = datetime.now().date()
        with SessionLocal() as session:
            users_num = session.query(UserModel).count()
            channels_num = session.query(ChannelModel).count()
            boys_num = session.query(UserModel).filter(UserModel.gender == Genders.MALE).count()
            girl_num = session.query(UserModel).filter(UserModel.gender == Genders.FEMALE).count()
            users_today = session.query(UserModel).filter(func.date(UserModel.created_datetime) == today).count()
            
            await event.edit(
                bot_stats(
                    users=users_num,
                    boys=boys_num,
                    girls=girl_num,
                    today=users_today,
                    channels=channels_num,
                ), 
                buttons=InlineButtons.ADMIN_PANEL
            )
        
    finally:
        raise StopPropagation

# endregion
