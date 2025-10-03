# region imports
from datetime import datetime, timedelta
from sqlalchemy import cast, Date, exists
from telethon.events import CallbackQuery, StopPropagation, NewMessage
from buttons.inline_buttons import InlineButtonsData, InlineButtons
from buttons.commands import Commands
from settings.strings import bot_stats
from functions.filters_functions import filter_admin_move
from settings.client import client
from settings.database import SessionLocal, UserModel, ChannelModel, Genders, ChatHistory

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
            users_invited = session.query(UserModel).filter(UserModel.invited_by != None).count()
            users_profile_completed = session.query(UserModel).filter(UserModel.profile_complete == True).count()
            users_with_chats = session.query(UserModel).filter(
                exists().where(
                    (ChatHistory.user_one_id == UserModel.id) | 
                    (ChatHistory.user_two_id == UserModel.id)
                ).correlate(UserModel)
            ).count()
            
            await event.edit(
                bot_stats(
                    users=users_num,
                    boys=boys_num,
                    girls=girl_num,
                    no_gender=users_without_gender,
                    success_chats=users_with_chats,
                    invited_users=users_invited,
                    completed_profiles=users_profile_completed,
                    users_today=users_today,
                    channels=channels_num,
                ), 
                buttons=InlineButtons.ADMIN_PANEL
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation

# endregion


# region Message Handlers

@client.on(event=NewMessage(pattern=fr"(?i)^({Commands.STATS})", incoming=True ,func=filter_admin_move))
async def bot_stats_command(event: CallbackQuery.Event) -> None:
    
    try:
        commands = str(event.message.message).split(" ")
        today = datetime.now()
        
        with SessionLocal() as session:
            users_num = session.query(UserModel)
            channels_num = session.query(ChannelModel)
            boys_num = session.query(UserModel).filter(UserModel.gender == Genders.MALE)
            girl_num = session.query(UserModel).filter(UserModel.gender == Genders.FEMALE)
            
            users_without_gender = session.query(UserModel).filter(UserModel.gender == None)
            users_invited = session.query(UserModel).filter(UserModel.invited_by != None)
            users_profile_completed = session.query(UserModel).filter(UserModel.profile_complete == True)
            users_with_chats = session.query(UserModel).filter(
                exists().where(
                    (ChatHistory.user_one_id == UserModel.id) | 
                    (ChatHistory.user_two_id == UserModel.id)
                ).correlate(UserModel)
            )

            if len(commands) == 3:

                _, time, date = commands
                datetime_limit = None

                if date.lower() == 'h' and time.isdigit() and 1 <= int(time) <= 24:
                    datetime_limit = datetime.now() - timedelta(hours=int(time))


                elif date.lower() == 'd' and time.isdigit() and int(time) >= 1:
                    datetime_limit = datetime.now() - timedelta(days=int(time))

                if datetime_limit:
                    users_num = users_num.filter(UserModel.created_datetime >= datetime_limit)
                    boys_num = boys_num.filter(UserModel.created_datetime >= datetime_limit)
                    girl_num = girl_num.filter(UserModel.created_datetime >= datetime_limit)
                    users_without_gender = users_without_gender.filter(UserModel.created_datetime >= datetime_limit)
                    users_invited = users_invited.filter(UserModel.created_datetime >= datetime_limit)
                    users_profile_completed = users_profile_completed.filter(UserModel.created_datetime >= datetime_limit)
                    users_today = session.query(UserModel).filter(cast(UserModel.created_datetime, Date) == datetime_limit.date())
                    users_with_chats = session.query(UserModel).filter(
                        exists().where(
                            ((ChatHistory.user_one_id == UserModel.id) | 
                            (ChatHistory.user_two_id == UserModel.id)) &
                            (ChatHistory.start_chat_datetime >= datetime_limit)
                        ).correlate(UserModel)
                    )
                    # ).filter(ChatHistory.start_chat_datetime >= datetime_limit)

            else:
                users_today = session.query(UserModel).filter(cast(UserModel.created_datetime, Date) == today.date())
            

            
            await event.reply(
                bot_stats(
                    users=users_num.count(),
                    boys=boys_num.count(),
                    girls=girl_num.count(),
                    no_gender=users_without_gender.count(),
                    success_chats=users_with_chats.count(),
                    invited_users=users_invited.count(),
                    completed_profiles=users_profile_completed.count(),
                    users_today=users_today.count(),
                    channels=channels_num.count(),
                ), 
                buttons=InlineButtons.ADMIN_PANEL
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation

# endregion
