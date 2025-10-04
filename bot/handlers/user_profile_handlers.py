# region imports

import re
from datetime import datetime, timedelta
from sqlalchemy import or_
from telethon.events import CallbackQuery, NewMessage, StopPropagation
from telethon.types import PeerChannel
from telethon.custom import Message
from telethon import Button
from telethon.types import InputGeoPoint, InputMediaGeoPoint
from buttons.inline_buttons import InlineButtonsData, InlineButtons
from buttons.text_buttons import TextButtons, TextButtonsString
from buttons.commands import Commands
from settings.strings import (
    ShowUserTypes,
    complete_profile, 
    my_account,
    silent_to,
    show_users,
    SILENT_MODE,
    GET_USERNAME,
    WELCOME_TO_FRIENDS,
    SELECT_FOR_EDIT,
    SEND_NAME,
    SEND_PROFILE_IMAGE,
    SEND_AGE,
    SEND_GENDER,
    SEND_PROVINCE,
    SEND_CITY,
    SEND_GPS,
    NAME_IS_LONG,
    NAME_CHANGED,
    ONLY_ENGLISH_NUMBER,
    USERNAME_CHANGED,
    AGE_MUST_BE_NUMBER,
    SELECT_AGE_FROM_KEYBOARD,
    AGE_CHANGED,
    GENDER_CHANGED,
    USE_BUTTONS,
    PROVINCE_NOT_FOUND,
    PROVINCE_CHANGED,
    CITY_CHANGED,
    CITY_NOT_FOUND,
    CITY_NOT_FOUND_IN_YOUR_PROVINCE,
    DELETE_ACCOUNT_QUESTION,
    DELETE_ACCOUNT_ACC,
    PROFILE_IMAGE_CHANGED,
    ERROR,
    BAD_GPS_CITY_NAME,
    GPS_CHANGED,
    PROFILE_COMPLETED,
    LIKERS_NOT_FOUND,
    FOLLOWERS_NOT_FOUND,
    FOLLOWINGS_NOT_FOUND,
    BLOCKS_NOT_FOUND,
    CHAT_HISTORY_NOT_FOUND,
)
from functions import filters_functions as filters
from functions.gps_functions import get_city_province, get_coordinates
from functions.step_functions import set_step, get_user_step, delete_step, Parts
from settings.client import client
from settings.database import SessionLocal, UserModel, ChatHistory, Genders, ProvinceModel, CityModel, BlockListModel, LikeModel, FollowModel
from settings.config import (
    BOY_DEFAULT_PROFILE,
    GIRL_DEFAULT_PROFILE, 
    USERNAME_LIMIT_MIN, 
    USERNAME_LIMIT_MAX,
    SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT,
    NAME_LEN_CHAR,
    AGE_MIN,
    AGE_MAX,
    MEDIA_CHANNEL,
    PROFILE_COMPLETE_BONUS,
)

# endregion

# region CallBackQuery Handlers


@client.on(event=CallbackQuery(data=InlineButtonsData.LIKE_STATUS, func=filters.filter_user_move))
async def change_like_status(event: CallbackQuery.Event) -> None:
    
    try:
        
        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.like_status = not user.like_status
            session.commit()
            
            await event.edit(
                my_account(user),
                buttons=InlineButtons.my_profile(like_status=user.like_status, private_chat_status=user.private_chat_status)
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.PRIVATE_CHAT_STATUS, func=filters.filter_user_move))
async def change_private_chat_status(event: CallbackQuery.Event) -> None:
    
    try:
        
        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.private_chat_status = not user.private_chat_status
            session.commit()
            
            await event.edit(
                my_account(user),
                buttons=InlineButtons.my_profile(like_status=user.like_status, private_chat_status=user.private_chat_status)
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_silent_modes))
async def select_silents_modes(event: CallbackQuery.Event) -> None:
    
    try:
        
        silent_for_min = str(event.data.decode()).replace(InlineButtonsData.SILENT_FOR_MIN.decode(), '')

        if not silent_for_min.isnumeric():
            return
        
        silent_for_min = int(silent_for_min)
        
        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.silent_to = datetime.now() + timedelta(minutes=silent_for_min)
            session.commit()
            
            await event.edit(
                silent_to(user.silent_to),
                buttons=InlineButtons.CANCEL_SILENT
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.CANCEL_SILENT, func=filters.filter_user_move))
async def show_silents_modes(event: CallbackQuery.Event) -> None:
    
    try:
        
        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.silent_to = datetime.now()
            session.commit()
            
            await event.edit(
                SILENT_MODE,
                buttons=InlineButtons.SILENT_PLANS
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.EDIT_ACCOUNT, func=filters.filter_user_move))
async def edit_profile(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.delete()
        await event.respond(SELECT_FOR_EDIT, buttons=InlineButtons.SELECT_FOR_EDIT)
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.EDIT_USERNAME, func=filters.filter_user_move))
async def edit_username_set_step(event: CallbackQuery.Event) -> None:
    
    try:
        
        await set_step(event.sender_id, Parts.GET_USERNAME)
        await event.delete()
        await event.respond(GET_USERNAME, buttons=TextButtons.CANCEL_USER)
    
    except Exception as e:
        print(e)
        await delete_step(event.sender_id)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.CHANGE_NAME, func=filters.filter_user_move))
async def change_name_set_step(event: CallbackQuery.Event) -> None:
    
    try:
        
        await set_step(event.sender_id, Parts.CHANGE_NAME)
        await event.delete()
        await event.respond(SEND_NAME, buttons=TextButtons.CANCEL_USER)
    
    except Exception as e:
        print(e)
        await delete_step(event.sender_id)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.CHANGE_PROFILE_IMAGE, func=filters.filter_user_move))
async def change_profile_image_set_step(event: CallbackQuery.Event) -> None:
    
    try:
        
        await set_step(event.sender_id, Parts.CHANGE_PROFILE_IMAGE)
        await event.delete()
        await event.respond(SEND_PROFILE_IMAGE, buttons=TextButtons.CANCEL_USER)
    
    except Exception as e:
        print(e)
        await delete_step(event.sender_id)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.CHANGE_AGE, func=filters.filter_user_move))
async def change_age_set_step(event: CallbackQuery.Event) -> None:
    
    try:
        
        await set_step(event.sender_id, Parts.CHANGE_AGE)
        await event.delete()
        await event.respond(SEND_AGE, buttons=TextButtons.ages())
    
    except Exception as e:
        print(e)
        await delete_step(event.sender_id)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.CHANGE_CITY, func=filters.filter_user_move))
async def change_city_set_step(event: CallbackQuery.Event) -> None:
    
    try:
        
        with SessionLocal() as session:
            provinces = session.query(ProvinceModel).all()
            if not provinces:
                return
            await set_step(event.sender_id, Parts.CHANGE_PROVINCE)
            await event.delete()
            await event.respond(SEND_PROVINCE, buttons=TextButtons.provinces_or_citys_items(provinces))
    
    except Exception as e:
        print(e)
        await delete_step(event.sender_id)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.CHANGE_GENDER, func=filters.filter_user_move))
async def change_gender_set_step(event: CallbackQuery.Event) -> None:
    
    try:
        
        await set_step(event.sender_id, Parts.CHANGE_GENDER)
        await event.delete()
        await event.respond(SEND_GENDER, buttons=TextButtons.GENDERS)
    
    except Exception as e:
        print(e)
        await delete_step(event.sender_id)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_show_likers))
async def show_likers(event: CallbackQuery.Event) -> None:
    
    try:
        number = str(event.data.decode()).replace(InlineButtonsData.SHOW_LIKERS.decode(), '')
        
        if not number.isnumeric():
            return
        
        number = int(number)

        with SessionLocal() as session:

            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            start = (number - 1) * SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT
            end = start + SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT

            likers = session.query(UserModel).join(UserModel.likes).filter(LikeModel.liked_user_id == event.sender_id).slice(start, end).all()

            if not likers:
                await event.answer(LIKERS_NOT_FOUND, alert=True)
                return

            await event.delete()
            await event.respond(
                await show_users(user, likers, ShowUserTypes.LIKERS), 
                buttons=InlineButtons.show_likers(number, is_end=True if len(likers) <= end else False)
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.FRIENDS, func=filters.filter_user_move))
async def show_friends(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.delete()
        await event.respond(WELCOME_TO_FRIENDS, buttons=InlineButtons.SELECT_SHOW_FRIENDS_TYPE)
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_show_followers))
async def show_followers(event: CallbackQuery.Event) -> None:
    
    try:
        number = str(event.data.decode()).replace(InlineButtonsData.SHOW_FOLLOWERS.decode(), '')
        
        if not number.isnumeric():
            return
        
        number = int(number)

        with SessionLocal() as session:

            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            start = (number - 1) * SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT
            end = start + SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT

            followers = session.query(UserModel).join(UserModel.followings).filter(FollowModel.followed_user_id == event.sender_id).slice(start, end).all()

            if not followers:
                await event.answer(FOLLOWERS_NOT_FOUND, alert=True)
                return

            await event.delete()
            await event.respond(
                await show_users(user, followers, ShowUserTypes.FOLLOWERS), 
                buttons=InlineButtons.show_likers(number, is_end=True if len(followers) <= end else False)
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_show_followings))
async def show_followings(event: CallbackQuery.Event) -> None:
    
    try:
        number = str(event.data.decode()).replace(InlineButtonsData.SHOW_FOLLOWINGS.decode(), '')
        
        if not number.isnumeric():
            return
        
        number = int(number)

        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            start = (number - 1) * SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT
            end = start + SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT

            followings = session.query(UserModel).join(UserModel.followers).filter(FollowModel.follower_user_id == event.sender_id).slice(start, end).all()
            
            if not followings:
                await event.answer(FOLLOWINGS_NOT_FOUND, alert=True)
                return

            await event.delete()
            await event.respond(
                await show_users(user, followings, ShowUserTypes.FOLLOWINGS), 
                buttons=InlineButtons.show_likers(number, is_end=True if len(followings) <= end else False)
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.LOCATION, func=filters.filter_user_move))
async def show_location(event: CallbackQuery.Event) -> None:
    
    try:
                
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            x, y = (user.gps_x, user.gps_y) if (user.gps_x and user.gps_y) else (user.city.gps_x, user.city.gps_y)
            media = InputGeoPoint(y, x)

            await event.delete()
            await client.send_file(event.chat_id, InputMediaGeoPoint(media), buttons=InlineButtons.GET_GPS)
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.GET_GPS, func=filters.filter_user_move))
async def get_gps_set_step(event: CallbackQuery.Event) -> None:
    
    try:
        
        await set_step(event.sender_id, Parts.CHANGE_GPS)
        await event.delete()
        await event.respond(SEND_GPS, buttons=TextButtons.GET_GPS, link_preview=False)
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.DELETE_ACCOUNT, func=filters.filter_user_move))
async def delete_account(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.delete()
        await event.respond(DELETE_ACCOUNT_QUESTION, buttons=InlineButtons.DELETE_ACCOUNT)
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.ACC_DELETE_ACCOUNT, func=filters.filter_user_move))
async def acc_delete_account(event: CallbackQuery.Event) -> None:
    
    try:
        
        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            session.delete(user)
            session.commit()

            await event.delete()
            await event.respond(DELETE_ACCOUNT_ACC, buttons=Button.clear())
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.REJECT_DELETE_ACCOUNT, func=filters.filter_user_move))
async def reject_delete_account(event: CallbackQuery.Event) -> None:
    
    try:
        
        await event.delete()
        await user_account_info(event)
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_show_chat_history))
async def show_recent_conversations(event: CallbackQuery.Event) -> None:
    
    try:
        
        number = str(event.data.decode()).replace(InlineButtonsData.SHOW_CHAT_HISTORY.decode(), '')
        
        if not number.isnumeric():
            return
        
        number = int(number)

        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            if not user.chats:
                await event.answer(CHAT_HISTORY_NOT_FOUND, alert=True)
                return
            
            start = (number - 1) * SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT
            end = start + SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT

            user_q = (
                session.query(UserModel)
                .join(
                    ChatHistory,
                    or_(
                        ChatHistory.user_one_id == UserModel.user_id,
                        ChatHistory.user_two_id == UserModel.user_id
                    )
                )
                .filter(
                    or_(
                        ChatHistory.user_one_id == event.sender_id,
                        ChatHistory.user_two_id == event.sender_id
                    )
                )
                .filter(UserModel.user_id != event.sender_id)
            )

            users = user_q.slice(start, end).all()
            users_num = user_q.count()

            await event.delete()
            await event.respond(
                await show_users(user, users, ShowUserTypes.CHAT_HISTORY),
                buttons=InlineButtons.show_chat_history(number, is_end=True if users_num <= end else False)
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.COMPLETE_PROFILE, func=filters.filter_user_move))
async def complete_my_profile(event: CallbackQuery.Event) -> None:
    
    try:

        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            if user.profile_address in (GIRL_DEFAULT_PROFILE, BOY_DEFAULT_PROFILE):
                
                await set_step(event.sender_id, Parts.CHANGE_PROFILE_IMAGE)
                await event.delete()
                await event.respond(SEND_PROFILE_IMAGE, buttons=TextButtons.CANCEL_USER)

            elif user.gps_x == user.city.gps_x and user.city.gps_y:
                await set_step(event.sender_id, Parts.CHANGE_GPS)
                await event.delete()
                await event.respond(SEND_GPS, buttons=TextButtons.GET_GPS, link_preview=False)

            else:
                return
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_show_blocks))
async def show_blocks(event: CallbackQuery.Event) -> None:
    
    try:
        
        number = str(event.data.decode()).replace(InlineButtonsData.SHOW_BLOCKS.decode(), '')
        
        if not number.isnumeric():
            return
        
        number = int(number)

        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            if not user.chats:
                await event.answer(BLOCKS_NOT_FOUND, alert=True)
                return
            
            start = (number - 1) * SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT
            end = start + SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT

            user_q = session.query(UserModel).filter(BlockListModel.blocker_user_id == event.sender_id)
            users = user_q.slice(start, end).all()
            users_num = user_q.count()

            await event.delete()
            await event.respond(
                await show_users(user, users),
                buttons=InlineButtons.show_blocks(number, is_end=True if users_num <= end else False)
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation

# endregion


# region NewMessage Handlers


@client.on(event=NewMessage(incoming=True, pattern=TextButtonsString.MY_ACCOUNT, func=filters.filter_user_move))
async def user_account_info(event: Message) -> None:
    
    try:
        
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            
            profile = None
            profile_change = False

            if user.profile_address in (BOY_DEFAULT_PROFILE, GIRL_DEFAULT_PROFILE):

                profile_change = True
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

            
            msg = await client.send_file(
                event.chat_id, 
                file=profile,
                caption=my_account(user),
                buttons=InlineButtons.my_profile(like_status=user.like_status, private_chat_status=user.private_chat_status)
            )
            
            gps_added = True if user.gps_x == user.city.gps_x and user.gps_y == user.city.gps_y else False
            
            if not user.profile_complete and (profile_change or gps_added):
                
                await msg.reply(
                    complete_profile(profile_change, gps_added),
                    buttons=InlineButtons.COMPLETE_PROFILE
                )
            
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=NewMessage(incoming=True, pattern=fr"(?i)^{Commands.SILENT}$", func=filters.filter_user_move))
async def show_silents_plans(event: Message) -> None:
    
    try:
        
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            if datetime.now() >= user.silent_to:
                await event.reply(SILENT_MODE, buttons=InlineButtons.SILENT_PLANS)
            else:
                await event.reply(silent_to(user.silent_to), buttons=InlineButtons.CANCEL_SILENT)
            
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=NewMessage(incoming=True, pattern=fr".*", func=filters.filter_change_name))
async def change_name(event: Message) -> None:
    
    try:
        
        name = event.message.message
        
        if len(name) > NAME_LEN_CHAR:
            await event.reply(NAME_IS_LONG, buttons=TextButtons.CANCEL_USER)
            return

        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.name = name
            session.commit()
            
            await delete_step(event.sender_id)

            await event.reply(NAME_CHANGED, buttons=TextButtons.START_MENU)
            await user_account_info(event)
            
    except Exception as e:
        print(e)
        
    finally:

        raise StopPropagation


@client.on(event=NewMessage(incoming=True, pattern=fr".*", func=filters.filter_change_age))
async def change_age(event: Message) -> None:
    
    try:
        
        age = str(event.message.message)

        if not age.isnumeric():
            await event.reply(AGE_MUST_BE_NUMBER, buttons=TextButtons.ages())
            return
        
        age = int(age)

        if not (AGE_MIN < age < AGE_MAX):
            await event.reply(SELECT_AGE_FROM_KEYBOARD, buttons=TextButtons.ages())
            return
        
        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.age = age
            session.commit()

            await delete_step(event.sender_id)
            
            await event.reply(AGE_CHANGED, buttons=TextButtons.START_MENU)
            await user_account_info(event)
            
    except Exception as e:
        print(e)
        
    finally:

        raise StopPropagation


@client.on(event=NewMessage(incoming=True, pattern=fr".*", func=filters.filter_change_gender))
async def change_gender(event: Message) -> None:
    
    try:
        
        gender = str(event.message.message)

        if gender not in (TextButtonsString.IM_BOY, TextButtonsString.IM_GIRL):
            await event.reply(USE_BUTTONS, buttons=TextButtons.GENDERS)
            return
        
        is_boy = True if str(event.message.message) == TextButtonsString.IM_BOY else False
        
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.gender = Genders.MALE if is_boy else Genders.FEMALE
            session.commit()

            await delete_step(event.sender_id)
            
            await event.reply(GENDER_CHANGED, buttons=TextButtons.START_MENU)
            await user_account_info(event)
            
    except Exception as e:
        print(e)
        
    finally:

        raise StopPropagation


@client.on(event=NewMessage(incoming=True, func=filters.filter_change_profile_image))
async def change_profile_image(event: Message) -> None:
    
    try:

        if not (event.media and event.media.photo) or event.message.message:
            await event.reply(SEND_PROFILE_IMAGE, buttons=TextButtons.CANCEL_USER)
            return

        saved_profile = await client.send_message(PeerChannel(MEDIA_CHANNEL), message=event.message)

        with SessionLocal() as session:

            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            
            user.profile_address = f"{MEDIA_CHANNEL}/{saved_profile.id}"
            session.commit()

            await delete_step(event.sender_id)

            await event.reply(PROFILE_IMAGE_CHANGED, buttons=TextButtons.START_MENU)

            if not user.gps_x and not user.gps_y and not user.profile_complete:

                user.profile_complete = True
                user.balance += PROFILE_COMPLETE_BONUS
                session.commit()

                await event.respond(PROFILE_COMPLETED, buttons=TextButtons.START_MENU)
            
            await user_account_info(event)
    
    except StopPropagation:
        pass

    except Exception as e:
        print(e)
        await delete_step(event.sender_id)
        await event.reply(ERROR, buttons=Button.clear())
        await user_account_info(event)
        
    finally:

        raise StopPropagation


@client.on(event=NewMessage(incoming=True, pattern=fr".*", func=filters.filter_change_province))
async def change_province(event: Message) -> None:
    
    try:
        
        province_name = str(event.message.message)
        
        with SessionLocal() as session:
            
            province_query = session.query(ProvinceModel)
            province = province_query.filter_by(name=province_name).first()
            
            if not province:
                provinces = province_query.all()
                await event.reply(PROVINCE_NOT_FOUND, buttons=TextButtons.provinces_or_citys_items(provinces))
                return
                    
            await set_step(event.sender_id, Parts.CHANGE_CITY, provice_id=province.id)

            await event.respond(PROVINCE_CHANGED, buttons=TextButtons.provinces_or_citys_items(province.citys))
            
    except Exception as e:
        print(e)
        
    finally:

        raise StopPropagation


@client.on(event=NewMessage(incoming=True, pattern=fr".*", func=filters.filter_change_city))
async def change_city(event: Message) -> None:
    
    try:
        
        city_name = str(event.message.message)
        user_step = await get_user_step(event.sender_id)

        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            city_query = session.query(CityModel)
            city = city_query.filter_by(name=city_name).first()
            province = session.query(ProvinceModel).filter_by(id=user_step.provice_id).first()

            if not province:
                await delete_step(event.sender_id)
                await event.reply(ERROR, buttons=Button.clear())
                await user_account_info(event)
                return

            if not city:
                await event.reply(CITY_NOT_FOUND, buttons=TextButtons.provinces_or_citys_items(province.citys))
                return
            
            if user_step.provice_id != city.province.id:
                await event.reply(CITY_NOT_FOUND_IN_YOUR_PROVINCE, buttons=TextButtons.provinces_or_citys_items(city.province))
                return
            
            if user.city.name != city.name:
                user.gps_x = city.gps_x
                user.gps_y = city.gps_y
            
            user.province = province
            user.city = city
            session.commit()

            await delete_step(event.sender_id)
            
            await event.reply(CITY_CHANGED, buttons=TextButtons.START_MENU)
            await user_account_info(event)

    except Exception as e:
        print(e)
        
    finally:

        raise StopPropagation


@client.on(event=NewMessage(incoming=True, pattern=fr".*", func=filters.filter_change_username))
async def change_username(event: Message) -> None:
    
    try:
        
        username = event.message.message
        
        if not re.match(fr"[A-Za-z0-9]", username) or not (USERNAME_LIMIT_MIN <= len(username) <= USERNAME_LIMIT_MAX):
            await event.reply(ONLY_ENGLISH_NUMBER, buttons=TextButtons.CANCEL_USER)
            return

        with SessionLocal() as session:

            check_username = session.query(UserModel).filter_by(username=username).first()

            if check_username:
                await event.reply(ONLY_ENGLISH_NUMBER, buttons=TextButtons.CANCEL_USER)
                return
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.username = username
            session.commit()
            
            await delete_step(event.sender_id)

            await event.reply(USERNAME_CHANGED, buttons=TextButtons.START_MENU)
            await user_account_info(event)
            
    except Exception as e:
        print(e)
        
    finally:

        raise StopPropagation


@client.on(event=NewMessage(incoming=True, func=filters.filter_change_gps))
async def change_location(event: Message) -> None:
    
    try:
        
        if not (event.media and event.media.geo):
            await event.reply(USE_BUTTONS, buttons=TextButtons.GET_GPS)
            return
        
        gps = event.media.geo
        x = gps.long
        y = gps.lat

        provice_name, city_name = get_city_province(x, y)

        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            if (city_name and provice_name) and ((user.city.name not in city_name) and (user.province.name not in provice_name)):
                await event.reply(BAD_GPS_CITY_NAME, buttons=TextButtons.GET_GPS)
                return

            user.gps_x = x
            user.gps_y = y

            session.commit()
            
            await delete_step(event.sender_id)

            await event.reply(GPS_CHANGED, buttons=TextButtons.START_MENU)
            
            if user.profile_address not in (BOY_DEFAULT_PROFILE, GIRL_DEFAULT_PROFILE) and not user.profile_complete:
                
                user.profile_complete = True
                user.balance += PROFILE_COMPLETE_BONUS
                session.commit()

                await event.respond(PROFILE_COMPLETED, buttons=TextButtons.START_MENU)
            
            await user_account_info(event)
            
    except Exception as e:
        print(e)
        
    finally:

        raise StopPropagation


# endregion

