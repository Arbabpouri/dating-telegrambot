# region imports
from datetime import datetime
from sqlalchemy import cast, Date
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
            users_today = session.query(UserModel).filter(cast(UserModel.created_datetime, Date) == today).count()
            users_without_gender = session.query(UserModel).filter(UserModel.gender == None).count()
            users_with_chats = session.query(UserModel).filter(UserModel.chats != []).count()
            users_invited = session.query(UserModel).filter(UserModel.inviter_id != None).count()
            users_profile_completed = session.query(UserModel).filter(UserModel.profile_complete == True).count()
            
            await event.edit(
                bot_stats(
                    users=users_num,
                    boys=boys_num,
                    girls=girl_num,
                    no_gender=users_without_gender,
                    success_chats=users_with_chats,
                    invited_users=users_invited,
                    completed_profiles=users_profile_completed,
                    today=users_today,
                    channels=channels_num,
                ), 
                buttons=InlineButtons.ADMIN_PANEL
            )
        
    finally:
        raise StopPropagation

# endregion
