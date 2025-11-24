# region imports

import time
from datetime import datetime, timedelta
from sqlalchemy import asc, literal, cast, Float
from telethon.events import CallbackQuery, NewMessage, StopPropagation, Raw
from telethon.types import PeerChannel, PeerUser, KeyboardButtonCallback, InputPeerUser, InputReplyToMessage
from telethon.tl.types import Updates, UpdateShortSentMessage, UpdateBotMessageReaction
from telethon.tl.functions.messages import SendMessageRequest, SendMediaRequest, SendReactionRequest
from telethon.custom import Message
from handlers.user_profile_handlers import user_account_info
from buttons.commands import Commands
from buttons.text_buttons import TextButtonsString, TextButtons
from buttons.inline_buttons import InlineButtons, InlineButtonsData, InlineButtonString, SearchBy, AdvancedSearchOrderBy
from functions import filters_functions as filters
from functions.step_functions import ChatManagment, Parts, get_user_step, set_step, delete_step
from settings.strings import (
    ShowUserTypes,
    GendersStrings,
    find_user,
    show_user,
    you_liked,
    you_followed,
    chat_request_sended,
    you_have_chat_request,
    send_direct_message,
    you_accept_chat_request,
    you_rejected_chat_request,
    your_chat_request_accepted,
    your_chat_request_rejected,
    you_have_direct_message,
    direct_message_sended,
    report_user,
    send_report_to_admin,
    user_reported,
    find_user,
    show_users,
    advanced_search_string,
    advanced_search_extract_info,
    province_selected_or_no,
    get_age,
    searching_user,
    chat_started,
    quest_for_end_chat,
    end_chat,
    delete_chat_history,
    USER_IS_SILENT,
    USER_SHOWED_YOUR_PROFILE,
    PRIVATE_CHAT_DEACTIVED,
    PRIVATE_CHAT_ACTIVED,
    START_MENU,
    IF_ONLINED_SEND_NOTIF_TO_YOU,
    IF_CHAT_ENDED_SEND_NOTIF_TO_YOU,
    SELECT_ORDER_BY,
    SELECT_USER_LAST_SEEN_RECENTLY,
    SELECT_ONE_PROVINCE,
    USERS_NOT_FOUND,
    SEND_DIRECT_MESSAGE_RULES,
    MANUAL_SEARCH_HELP,
    USER_NOT_FOUND,
    SOON,
    YOU_BLOCKED,
    USER_IS_BUSY,
    DIRECT_CHAR_MAX,
    SELECT_PROVINCE_ADVANCED_SEARCH,
    SEARCH_USER_CANCELED,
    DELETE_CHAT_HISTIRY_ERROR,
    CHAT_HISTORY_DELETED,
    REQUEST_EXPIRED,
    BALANCE_NOT_ENOUGHT,
    YOU_CANNOT_USE_COMMAND_IN_CHAT,
)
from settings.client import client
from settings.database import (
    SessionLocal,
    UserModel, 
    Genders, 
    LikeModel, 
    BlockListModel, 
    FollowModel, 
    ProvinceModel, 
    StandbyModeNotification, 
    WaitTypeEnum, 
    ChatHistory,
)
from settings.config import (
    BOY_DEFAULT_PROFILE, 
    GIRL_DEFAULT_PROFILE,
    ACC_CHAT_REQUSET_TIME_LIMIT,
    REPORT_CHANNEL,
    SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT,
    ADVANCED_SEARCH_LOG_CHANNEL,
)

chat_managment = ChatManagment()

# endregion

# region CallbackQuery Handlers

@client.on(event=CallbackQuery(func=filters.filter_set_notif))
async def set_notif(event: CallbackQuery.Event) -> None:

    try:
        
        data = str(event.data.decode())

        if data.startswith(InlineButtonsData.IF_CHAT_ENDED_SEND_NOTIF.decode()):
            text = IF_CHAT_ENDED_SEND_NOTIF_TO_YOU
            username = data.replace(InlineButtonsData.IF_CHAT_ENDED_SEND_NOTIF.decode(), '')
            wait_type = WaitTypeEnum.CHAT_FINISHED

        elif data.startswith(InlineButtonsData.IF_ONLINED_SEND_NOTIF.decode()):
            text = IF_ONLINED_SEND_NOTIF_TO_YOU
            username = data.replace(InlineButtonsData.IF_ONLINED_SEND_NOTIF.decode(), '')
            wait_type = WaitTypeEnum.ONLINE

        else:
            return
        
        with SessionLocal() as session:

            user = session.query(UserModel).filter_by(username=username).first()

            if not user:
                await event.edit(USER_NOT_FOUND)
                return

            notif = session.query(StandbyModeNotification).filter_by(waiter_id=event.sender_id, target_id=user.user_id).first()

            if not notif:
                notif = StandbyModeNotification(
                    wait_type=wait_type,
                    waiter_id=event.sender_id,
                    target_id=user.user_id
                )
                session.add(notif)
                session.commit()
            
            await event.reply(text)

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.PEERS_SEARCH, func=filters.filter_user_move))
async def peers_search_active_deactive(event: CallbackQuery.Event) -> None:

    try:
        
        with SessionLocal() as session:

            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            user.search_peers = not user.search_peers
            session.commit()
            await event.edit(find_user(), buttons=InlineButtons.manual_serach(user.search_peers))

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_like_user))
async def like_user(event: CallbackQuery.Event) -> None:

    try:

        username = str(event.data.decode()).replace(InlineButtonsData.LIKE.decode(), '')

        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            check_like = session.query(LikeModel).filter_by(liker_user_id=event.sender_id, liked_user_id=get_user.user_id).first()

            if not check_like:
                
                check_like = LikeModel(
                    liker_user_id=event.sender_id,
                    liked_user_id=get_user.user_id,
                )

                session.add(check_like)
                session.commit()

            me = check_like.liker_user

            user_step = await get_user_step(get_user.user_id)
            is_chating = True if user_step and user_step.step == Parts.CHAT else False
            await event.edit(
                show_user(get_user, me, is_chating=is_chating), 
                buttons=InlineButtons.show_user(get_user, me),
            )
            await client.send_message(PeerUser(get_user.user_id), you_liked(me))

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_dislike_user))
async def dislike_user(event: CallbackQuery.Event) -> None:

    try:

        username = str(event.data.decode()).replace(InlineButtonsData.DISLIKE.decode(), '')

        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            check_like = session.query(LikeModel).filter_by(liker_user_id=event.sender_id, liked_user_id=get_user.user_id).first()

            if check_like:
                me = check_like.liker_user
                session.delete(check_like)
                session.commit()

            else:
                me = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            user_step = await get_user_step(get_user.user_id)
            is_chating = True if user_step and user_step.step == Parts.CHAT else False
            await event.edit(
                show_user(get_user, me, is_chating=is_chating), 
                buttons=InlineButtons.show_user(get_user, me),
            )

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_follow_user))
async def follow_user(event: CallbackQuery.Event) -> None:

    try:

        username = str(event.data.decode()).replace(InlineButtonsData.FOLLOW.decode(), '')

        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            check_follow = session.query(FollowModel).filter_by(follower_user_id=event.sender_id, followed_user_id=get_user.user_id).first()

            if not check_follow:
                
                check_follow = FollowModel(
                    follower_user_id=event.sender_id,
                    followed_user_id=get_user.user_id,
                )

                session.add(check_follow)
                session.commit()

            me = check_follow.follower_user

            user_step = await get_user_step(get_user.user_id)
            is_chating = True if user_step and user_step.step == Parts.CHAT else False
            await event.edit(
                show_user(get_user, me, is_chating=is_chating), 
                buttons=InlineButtons.show_user(get_user, me),
            )

            await client.send_message(PeerUser(get_user.user_id), you_followed(me))

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_unfollow_user))
async def unfollow_user(event: CallbackQuery.Event) -> None:

    try:

        username = str(event.data.decode()).replace(InlineButtonsData.UNFOLLOW.decode(), '')

        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            check_follow = session.query(FollowModel).filter_by(follower_user_id=event.sender_id, followed_user_id=get_user.user_id).first()

            if check_follow:
                me = check_follow.follower_user
                session.delete(check_follow)
                session.commit()

            else:
                me = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            user_step = await get_user_step(get_user.user_id)
            is_chating = True if user_step and user_step.step == Parts.CHAT else False
            await event.edit(
                show_user(get_user, me, is_chating=is_chating), 
                buttons=InlineButtons.show_user(get_user, me),
            )

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_block_user))
async def block_user(event: CallbackQuery.Event) -> None:

    try:

        username = str(event.data.decode()).replace(InlineButtonsData.BLOCK_USER.decode(), '')

        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            check_block = session.query(BlockListModel).filter_by(blocker_user_id=event.sender_id, blocked_user_id=get_user.user_id).first()

            if not check_block:
                
                check_block = BlockListModel(
                    blocker_user_id=event.sender_id,
                    blocked_user_id=get_user.user_id,
                )

                session.add(check_block)
                session.commit()

            me = check_block.blocker_user
            
            user_step = await get_user_step(get_user.user_id)
            is_chating = True if user_step and user_step.step == Parts.CHAT else False
            await event.edit(
                show_user(get_user, me, is_chating=is_chating), 
                buttons=InlineButtons.show_user(get_user, me),
            )

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_unblock_user))
async def unblock_user(event: CallbackQuery.Event) -> None:

    try:

        username = str(event.data.decode()).replace(InlineButtonsData.UNBLOCK_USER.decode(), '')

        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            check_block = session.query(BlockListModel).filter_by(blocker_user_id=event.sender_id, blocked_user_id=get_user.user_id).first()

            if check_block:
                me = check_block.blocker_user
                session.delete(check_block)
                session.commit()

            else:
                me = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            user_step = await get_user_step(get_user.user_id)
            is_chating = True if user_step and user_step.step == Parts.CHAT else False
            await event.edit(
                show_user(get_user, me, is_chating=is_chating), 
                buttons=InlineButtons.show_user(get_user, me),
            )

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_send_gift_to_user))
async def send_gift_to_user(event: CallbackQuery.Event) -> None:

    try:

        await event.answer(SOON, alert=True)

        # username = str(event.data.decode()).replace(InlineButtonsData.UNBLOCK_USER.decode(), '')

        # with SessionLocal() as session:

        #     get_user = session.query(UserModel).filter_by(username=username).first()

        #     if not get_user:
        #         await event.edit(USER_NOT_FOUND)
        #         return
            


    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_send_chat_request_to_user))
async def send_chat_request_to_user(event: CallbackQuery.Event) -> None:

    try:

        username = str(event.data.decode()).replace(InlineButtonsData.SEND_CHAT_REQUEST.decode(), '')

        with SessionLocal() as session:

            me = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            if me.balance <= 0:
                await event.answer(BALANCE_NOT_ENOUGHT, alert=True)
                return
            me.balance -= 1

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            if get_user.silent_to > datetime.now():
                await event.answer(USER_IS_SILENT)
                return
            
            check_block = session.query(BlockListModel).filter_by(blocker_user_id=get_user.user_id, blocked_user_id=event.sender_id).first()

            if check_block:

                await event.answer(YOU_BLOCKED)

                try:
                    await event.edit(show_user(get_user, me), buttons=InlineButtons.show_user(get_user, me))
                except: 
                    pass
                
                return

            try:
                await event.edit(show_user(get_user, me), buttons=InlineButtons.show_user(get_user, me))
            except: 
                pass
            
            await event.reply(chat_request_sended(get_user))
            await client.send_message(
                entity=PeerUser(get_user.user_id),
                message=you_have_chat_request(me),
                buttons=InlineButtons.send_chat_request(me.username, int(time.time()) + (ACC_CHAT_REQUSET_TIME_LIMIT * 60))
            )
            session.commit()

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_acc_send_chat_request_to_user))
async def acc_send_chat_request_to_user(event: CallbackQuery.Event) -> None:

    try:

        username, expire_timestamp = str(event.data.decode()).replace(InlineButtonsData.ACC_CHAT_REQUEST.decode(), '').split('_')

        if expire_timestamp.isnumeric() and time.time() > int(expire_timestamp):
            await event.answer(REQUEST_EXPIRED)
            return

        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            check_block = session.query(BlockListModel).filter_by(blocker_user_id=get_user.user_id, blocked_user_id=event.sender_id).first()

            if check_block:

                await event.answer(YOU_BLOCKED)                
                return
            
            user_step = await get_user_step(get_user.user_id)

            if user_step:
                await event.answer(USER_IS_BUSY)
                return
            
            me = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            room = await chat_managment.create_chat_for_two(user_one=me, user_two=get_user)

            if room and room.chat_started:
                

                await set_step(event.sender_id, Parts.CHAT, chat_id=room.chat_id)
                await set_step(get_user.user_id, Parts.CHAT, chat_id=room.chat_id)

                await event.reply(you_accept_chat_request(get_user), buttons=TextButtons.chat_buttons(me.private_chat_status))
                try:
                    await client.send_message(PeerUser(get_user.user_id), your_chat_request_accepted(me), buttons=TextButtons.chat_buttons(get_user.private_chat_status))
                except:
                    pass

                message = await event.get_message()
                await event.edit(message.message)
                
                chat = ChatHistory(
                    chat_id=room.chat_id,
                    user_one_id=room.user_one,
                    user_two_id=room.user_two
                )

                session.add(chat)

                return

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_reject_send_chat_request_to_user))
async def reject_send_chat_request_to_user(event: CallbackQuery.Event) -> None:

    try:

        username = str(event.data.decode()).replace(InlineButtonsData.REJECT_CHAT_REQUEST.decode(), '')

        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return

            me = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            
            await event.edit(
                you_rejected_chat_request(get_user),
            )

            await client.send_message(
                entity=PeerUser(get_user.user_id),
                message=your_chat_request_rejected(me),
            )

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_send_direct_message_to_user))
async def send_direct_message_to_user(event: CallbackQuery.Event) -> None:

    try:

        username = str(event.data.decode()).replace(InlineButtonsData.SEND_DIRECT_MESSAGE.decode(), '')

        with SessionLocal() as session:

            me = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            if me.balance <= 0:
                await event.answer(BALANCE_NOT_ENOUGHT, alert=True)
                return
            me.balance -= 1

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            check_block = session.query(BlockListModel).filter_by(blocker_user_id=get_user.user_id, blocked_user_id=event.sender_id).first()

            if check_block:

                await event.answer(YOU_BLOCKED)

                try:
                    await event.edit(show_user(get_user, me), buttons=InlineButtons.show_user(get_user, me))
                except: 
                    pass
                
                return

            try:
                await event.edit(show_user(get_user, me), buttons=InlineButtons.show_user(get_user, me))
            except: 
                pass
            
            await set_step(event.sender_id, Parts.GET_DIRECT_MESSAGE, anonymous_code=get_user.username)
            await event.reply(send_direct_message(get_user), buttons=TextButtons.CANCEL_USER)
            session.commit()

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_reply_direct_message_to_user))
async def reply_direct_message_to_user(event: CallbackQuery.Event) -> None:

    try:

        username = str(event.data.decode()).replace(InlineButtonsData.REPLY_DIRECT_MESSAGE.decode(), '')

        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            check_block = session.query(BlockListModel).filter_by(blocker_user_id=get_user.user_id, blocked_user_id=event.sender_id).first()

            if check_block:

                await event.answer(YOU_BLOCKED)
                return
            
            await set_step(event.sender_id, Parts.GET_DIRECT_MESSAGE, anonymous_code=get_user.username)
            await event.reply(send_direct_message(get_user), buttons=TextButtons.CANCEL_USER)

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_show_reports_items))
async def show_reports_item(event: CallbackQuery.Event) -> None:

    try:

        username = str(event.data.decode()).replace(InlineButtonsData.REPORT_USER.decode(), '')

        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            await event.reply(report_user(get_user), buttons=InlineButtons.report_user(get_user.username))

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# CallbackQuery handler, like user
@client.on(event=CallbackQuery(func=filters.filter_select_reports_items))
async def select_report_item(event: CallbackQuery.Event) -> None:

    try:

        _, username, report_item = str(event.data.decode()).split('_')

        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.edit(USER_NOT_FOUND)
                return
            
            me = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            
            await event.edit(user_reported(get_user))
            await client.send_message(
                entity=PeerChannel(REPORT_CHANNEL),
                message=send_report_to_admin(get_user, me, InlineButtonString.reports_items(int(report_item))),
                buttons=InlineButtons.user_reported(get_user.user_id)
            )

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_select_search_by))
async def select_search_by(event: CallbackQuery.Event) -> None:
    
    try:
        
        search_type = str(event.data.decode()).replace(InlineButtonsData.SELECT_SEARCH_BY.decode(), '')
        
        if not search_type.isnumeric():
            search_type
        
        search_type = int(search_type)

        match search_type:

            case SearchBy.PROVINCE:

                search_type_str = InlineButtonString.FELLOW_PROVINCE

            case SearchBy.MANUAL:

                search_type_str = TextButtonsString.SEARCH_PREMIUM_USERS

            case SearchBy.AGE:

                search_type_str = InlineButtonString.PEERS

            case SearchBy.NEW_USERS:

                search_type_str = InlineButtonString.NEW_USERS

            case SearchBy.NO_BUSY:

                search_type_str = InlineButtonString.NOT_BUSY

            case SearchBy.NEAR_USERS:

                search_type_str = InlineButtonString.NEAR_USERS

            case _:

                search_type_str = TextButtonsString.SEARCH_PREMIUM_USERS

        await event.edit(find_user(search_type_str), buttons=InlineButtons.select_gender_for_search(search_type))
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_show_search_by))
async def search_show_user(event: CallbackQuery.Event) -> None:
    
    try:

        _, search_type, gender, page = str(event.data.decode()).split("_")
        
        if not (search_type.isnumeric() and page.isnumeric() and gender.isnumeric()):
            return
        
        search_type = int(search_type)
        page = int(page)
        gender = int(gender)
        
        start = (page - 1) * SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT
        end = start + SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT

        users = []
        users_num = 0
        
        with SessionLocal() as session:

            
            users_q = session.query(UserModel)
            user = users_q.filter_by(user_id=event.sender_id).first()
            users_q = users_q.filter(UserModel.user_id != event.sender_id, UserModel.name != None)

            if gender == Genders.MALE:

                users_q = users_q.filter(UserModel.gender == Genders.MALE)

            elif gender == Genders.FEMALE:
                
                users_q = users_q.filter(UserModel.gender == Genders.FEMALE)

            match search_type:

                case SearchBy.PROVINCE:
                    
                    q = users_q.filter_by(province_id=user.province_id).order_by(UserModel.last_update.desc())
                    users = q.slice(start, end).all()
                    users_num = q.count()

                case SearchBy.MANUAL:

                    users = users_q.order_by(UserModel.last_update.desc()).slice(start, end).all()
                    users_num = users_q.count()

                case SearchBy.AGE:

                    q = users_q.filter_by(age=user.age).order_by(UserModel.last_update.desc())
                    users = q.slice(start, end).all()
                    users_num = q.count()

                case SearchBy.NEW_USERS:

                    q = users_q.order_by(UserModel.created_datetime.desc(), UserModel.last_update.desc())
                    users = q.slice(start, end).all()
                    users_num = q.count()

                case SearchBy.NO_BUSY:

                    users = []
                    users_q = users_q.order_by(UserModel.last_update.desc())

                    while len(users) < SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT:
                        
                        result = users_q.slice(start, end).all()
                        
                        if not result:
                            break 

                        for check_user in result:

                            if not await get_user_step(check_user.user_id):
                            
                                users.append(check_user)
                            
                                if len(users) >= SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT:
                                    break
                        
                        start += SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT
                        end = start + SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT
                    
                    users_num = users_q.count()

                case SearchBy.NEAR_USERS:

                    x_diff = cast(UserModel.gps_x, Float) - literal(user.gps_x)
                    y_diff = cast(UserModel.gps_y, Float) - literal(user.gps_y)

                    distance_expr = (x_diff * x_diff) + (y_diff * y_diff)

                    q = users_q.with_entities(UserModel, distance_expr.label("distance")).order_by(
                        asc(distance_expr),
                        UserModel.last_update.desc()
                    )

                    users = q.slice(start, end).all()
                    users_num = q.count()

                    users = list(map(lambda x: x[0], users))

                case _:

                    users = users_q.order_by(UserModel.last_update.desc()).slice(start, end).all()
                    users_num = users_q.count()


            if not users:
                await event.edit(USERS_NOT_FOUND)
                return
            
            await event.edit(
                await show_users(user, users, ShowUserTypes.LAST_SEEN_RECENTLY), 
                buttons=InlineButtons.show_user_searched(search_type, gender, page, is_end=True if end >= users_num else False)
            )
    
    except Exception as e:
        print(e)
        
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.ADVANCED_SEARCH, func=filters.filter_user_move))
async def advanced_search(event: CallbackQuery.Event) -> None:

    try:
        
        await event.edit(find_user(InlineButtonString.ADVANCED_SEARCH), buttons=InlineButtons.SELECT_GENDER_ADVANCED_SEARCH)

    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_advanced_search_select_gender))
async def advanced_search_select_gender(event: CallbackQuery.Event) -> None:

    try:

        gender_code = str(event.data.decode()).split('_')[-1]

        if not gender_code.isnumeric():
            return
        
        gender_code = int(gender_code)
        gender = None

        if gender_code == Genders.MALE:
            gender = GendersStrings.MALE
        elif gender_code == Genders.FEMALE:
            gender = GendersStrings.FEMALE
        else:
            gender = GendersStrings.ALL

        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            provinces = session.query(ProvinceModel).all()

        await event.edit(
            advanced_search_string(gender, extra_text=SELECT_PROVINCE_ADVANCED_SEARCH),
            buttons=InlineButtons.select_province_advanced_search(provinces=provinces, selected_provinces=[], user_province_id=user.province_id)
        )

    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_advanced_select_province))
async def advanced_select_province(event: CallbackQuery.Event) -> None:

    try:

        province_id = str(event.data.decode()).split('_')[-1]

        try:        
            province_id = int(province_id)
        except:
            return
        
        message = await event.get_message()
        info = advanced_search_extract_info(message.message)
        provinces_selected = []
        
        with SessionLocal() as session:
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            provinces = session.query(ProvinceModel).all()
            
            if province_id == -1:
                provinces_selected = list(map(lambda province: province.name, provinces))

            else:
                
                provinces_selected = info.selected_provinces
                province = session.query(ProvinceModel).filter_by(id=province_id).first()
                
                if province:

                    if province.name in provinces_selected:
                        provinces_selected.remove(province.name)
                        await event.answer(province_selected_or_no(province_name=province.name, is_selected=False))
                    else:
                        provinces_selected.append(province.name)
                        await event.answer(province_selected_or_no(province_name=province.name, is_selected=True))

        await event.edit(
            advanced_search_string(
                gender=info.gender,
                provinces=provinces_selected,
                ages=info.age_range,
                last_seen=info.last_seen,
                extra_text=SELECT_PROVINCE_ADVANCED_SEARCH
            ),
            buttons=InlineButtons.select_province_advanced_search(
                provinces=provinces,
                selected_provinces=provinces_selected,
                user_province_id=user.province_id
            )
        )

    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.GET_AGE_RANGE_ADVANCED_SEARCH, func=filters.filter_user_move))
async def advanced_search_get_ages(event: CallbackQuery.Event) -> None:

    try:
        
        message = await event.get_message()

        info = advanced_search_extract_info(message.message)

        if not info.selected_provinces:
            await event.answer(SELECT_ONE_PROVINCE)
            return
        
        await event.edit(
            advanced_search_string(
                gender=info.gender,
                provinces=info.selected_provinces,
                ages=info.age_range,
                last_seen=info.last_seen,
                extra_text=get_age(is_min=True),
            ),
            buttons=InlineButtons.select_ages_advanced_search()
        )

    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation
    

@client.on(event=CallbackQuery(func=filters.filter_advanced_search_select_ages))
async def advanced_search_select_ages(event: CallbackQuery.Event) -> None:

    try:

        age = str(event.data.decode()).split('_')[-1]

        if not age.isnumeric():
            return
        
        age = int(age)

        message = await event.get_message()

        info = advanced_search_extract_info(message.message)
        buttons = None

        extra_text = SELECT_USER_LAST_SEEN_RECENTLY

        if not info.age_range[0]:

            info.age_range[0] = age
            extra_text = get_age(is_min=False)
            buttons = InlineButtons.select_ages_advanced_search()

        elif not info.age_range[1]:

            info.age_range[1] = age
            buttons = InlineButtons.SELECT_LAST_SEEN_RECENTLY_ADVANCED_SEARCH
        
        if (info.age_range[0] and info.age_range[1]) and (info.age_range[0] > info.age_range[1]):

            info.age_range[0], info.age_range[1] = info.age_range[1], info.age_range[0]
                
        await event.edit(
            advanced_search_string(
                gender=info.gender,
                provinces=info.selected_provinces,
                ages=info.age_range,
                last_seen=info.last_seen,
                extra_text=extra_text
            )
            ,buttons=buttons
        )



    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_advanced_search_select_last_seen))
async def advanced_search_select_last_seen(event: CallbackQuery.Event) -> None:

    try:
        
        last_seen_plan = str(event.data.decode()).split('_')[-1]

        if not last_seen_plan.isnumeric():
            return
        
        last_seen_plan = int(last_seen_plan)

        message = await event.get_message()
        button_text = None

        for row in message.reply_markup.rows:

            for button in row.buttons:

                if isinstance(button, KeyboardButtonCallback) and button.data == event.data:
                    button_text = button.text
                    break
        
        if not button_text:
            return
        
        info = advanced_search_extract_info(message.message)

        info.last_seen = button_text
        
        text = advanced_search_string(
            gender=info.gender,
            provinces=info.selected_provinces,
            ages=info.age_range,
            last_seen=info.last_seen,
        )

        search_saved = await client.send_message(PeerChannel(ADVANCED_SEARCH_LOG_CHANNEL), text)

        await event.edit(text + f"\n\n{SELECT_ORDER_BY}", buttons=InlineButtons.order_by_advanced_search(search_saved.id))

    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation
    

@client.on(event=CallbackQuery(func=filters.filter_advanced_search))
async def advanced_search_with_order(event: CallbackQuery.Event) -> None:

    try:
        
        _, search_message_id, order_by, page = str(event.data.decode()).split('_')

        if not (search_message_id.isnumeric() and order_by.isnumeric() and page.isnumeric()):
            return
        
        search_message_id = int(search_message_id)
        order_by = int(order_by)
        page = int(page)

        search_message = await client.get_messages(PeerChannel(ADVANCED_SEARCH_LOG_CHANNEL), ids=search_message_id)

        if not search_message:
            return
        
        info = advanced_search_extract_info(search_message.message)

        with SessionLocal() as session:

            users_query = session.query(UserModel)
            users_query = users_query.filter(UserModel.user_id != event.sender_id, UserModel.name != None)
            

            # filter genders
            if info.gender == GendersStrings.MALE:
                users_query = users_query.filter_by(gender=Genders.MALE)

            elif info.gender == GendersStrings.FEMALE:
                users_query.filter_by(gender=Genders.FEMALE)

            # filter provinces
            users_query = users_query.join(UserModel.province).filter(ProvinceModel.name.in_(info.selected_provinces))

            # filter ages
            users_query = users_query.filter(info.age_range[0] <= UserModel.age, UserModel.age <= info.age_range[1])


            datetime_now = datetime.now()

            # filter last update
            match info.last_seen:

                case InlineButtonString.LAST_SEEN_1_HOURS_AGO:
                    users_query = users_query.filter(datetime_now - timedelta(minutes=60) < UserModel.last_update)

                case InlineButtonString.LAST_SEEN_6_HOURS_AGO:
                    users_query = users_query.filter(datetime_now - timedelta(minutes=360) < UserModel.last_update)

                case InlineButtonString.LAST_SEEN_1_DAY_AGO:
                    users_query = users_query.filter(datetime_now - timedelta(days=1) < UserModel.last_update)

                case InlineButtonString.LAST_SEEN_3_DAY_AGO:
                    users_query = users_query.filter(datetime_now - timedelta(days=3) < UserModel.last_update)

                case InlineButtonString.LAST_SEEN_7_DAY_AGO:
                    users_query = users_query.filter(datetime_now - timedelta(days=7) < UserModel.last_update)

            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            start = (page - 1) * SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT
            end = start + SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT
            users = []

            # order by :
            match order_by:

                case AdvancedSearchOrderBy.NEAR_USERS:
                    x_diff = cast(UserModel.gps_x, Float) - literal(user.gps_x)
                    y_diff = cast(UserModel.gps_y, Float) - literal(user.gps_y)

                    distance_expr = (x_diff * x_diff) + (y_diff * y_diff)

                    users_query = users_query.with_entities(UserModel, distance_expr.label("distance")).order_by(asc(distance_expr))

                    users = users_query.slice(start, end).all()
                    users = list(map(lambda x: x[0], users))

                case AdvancedSearchOrderBy.LAST_SEEN_RECENTLY:
                    users_query = users_query.order_by(UserModel.last_update.desc())
                    users = users_query.slice(start, end).all()

                case AdvancedSearchOrderBy.MAX_AGE:
                    users_query = users_query.order_by(UserModel.age.desc())
                    users = users_query.slice(start, end).all()

                case AdvancedSearchOrderBy.MIN_AGE:
                    users_query = users_query.order_by(UserModel.age.asc())
                    users = users_query.slice(start, end).all()

                case AdvancedSearchOrderBy.ONLY_ONLINE_NO_BUSY:

                    while len(users) < SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT:
                        
                        users_query = users_query.filter(datetime_now - timedelta(seconds=10) < UserModel.last_update)
                        result = users_query.slice(start, end).all()
                        
                        if not result:
                            break 

                        for check_user in result:

                            if not await get_user_step(check_user.user_id):
                            
                                users.append(check_user)
                            
                                if len(users) >= SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT:
                                    break
                        
                        start += SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT
                        end = start + SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT

            
            # print(users_query)
            users_num = users_query.count()

            if not users:
                await event.reply(USER_NOT_FOUND)
                return
            
            await event.reply(
                await show_users(user, users, ShowUserTypes.ADVANCED_SEARCH),
                buttons=InlineButtons.advanced_search(page, is_end=True if users_num >= end else False)
            )

    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_search_chat))
async def search_user_for_chat(event: CallbackQuery.Event) -> None:

    try:
        
        gender = str(event.data.decode()).split('_')[-1]

        if not gender.isnumeric():
            return
        
        gender = int(gender)

        with SessionLocal() as session:
            
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            if gender == Genders.MALE:
                search_of = InlineButtonString.BOY_SEARCH
                if user.balance <= 0:
                    await event.answer(BALANCE_NOT_ENOUGHT, alert=True)
                    return
                user.balance -= 2
            elif gender == Genders.FEMALE:
                search_of = InlineButtonString.GIRL_SEARCH
                if user.balance <= 0:
                    await event.answer(BALANCE_NOT_ENOUGHT, alert=True)
                    return
                user.balance -= 2
            else:
                search_of = InlineButtonString.CHANCE_SEARCH
                user.balance -= 1
            
            room = await chat_managment.create_or_join_chat(user=user, for_gender=gender, search_peers=user.search_peers)
            
            await event.edit(searching_user(search_of), buttons=InlineButtons.CANCEL_SEARCHIN)
            
            if room and room.chat_started:
                
                another_person = room.user_two if room.user_one == event.sender_id else room.user_one
                another_person_db = session.query(UserModel).filter_by(user_id=another_person).first()

                await set_step(event.sender_id, Parts.CHAT, chat_id=room.chat_id)
                await set_step(another_person, Parts.CHAT, chat_id=room.chat_id)

                await event.respond(chat_started(another_person_db), buttons=TextButtons.chat_buttons(user.private_chat_status))
                try:
                    await client.send_message(PeerUser(another_person), chat_started(user), buttons=TextButtons.chat_buttons(another_person_db.private_chat_status))
                except:
                    pass
                
                chat = ChatHistory(
                    chat_id=room.chat_id,
                    user_one_id=room.user_one,
                    user_two_id=room.user_two
                )

                session.add(chat)
                session.commit()

                return
            
    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.CANCEL_SEARCH, func=filters.filter_user_move))
async def cancel_search_user(event: CallbackQuery.Event) -> None:
    try:

        del_room = await chat_managment.delete_user_room(user_id=event.sender_id)

        if del_room:
            await event.edit(SEARCH_USER_CANCELED)

    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(data=InlineButtonsData.CANCEL_END_CHAT))
async def cancel_end_chat(event: CallbackQuery.Event) -> None:
    try:

        await event.delete()

    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


@client.on(event=CallbackQuery(func=filters.filter_acc_end_chat))
async def acc_end_chat(event: CallbackQuery.Event) -> None:
    try:

        chat_id = str(event.data.decode()).replace(InlineButtonsData.ACC_END_CHAT.decode(), '')

        if not chat_id:
            return
        
        get_room = await chat_managment.get_room(chat_id=chat_id)

        if not get_room:
            await event.delete()
            return

        delete_room = await chat_managment.delete_user_room(chat_id=chat_id)

        if not delete_room:
            return

        with SessionLocal() as session:

            chat = session.query(ChatHistory).filter_by(chat_id=chat_id).first()

            if chat:
                chat.end_chat_datetime = datetime.now()
                session.commit()
            
            another_user = get_room.user_two if event.sender_id == get_room.user_one else get_room.user_one
            another_user_db = session.query(UserModel).filter_by(user_id=another_user).first()
            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            await delete_step(event.sender_id)
            await delete_step(another_user)

            await event.respond(end_chat(another_user_db, True))
            await event.respond(delete_chat_history(chat_id=chat_id), buttons=TextButtons.START_MENU)

            if another_user_db:
            
                try:
                    await client.send_message(PeerUser(another_user), end_chat(user, False))
                    await client.send_message(PeerUser(another_user), delete_chat_history(chat_id=chat_id), buttons=TextButtons.START_MENU)

                except:
                    pass
            
        await event.delete()

    except Exception as e:
        print(e)
    
    finally:
        raise StopPropagation


# endregion


# region NewMessage Handlers


# NewMessage handler, manual serach
@client.on(event=NewMessage(pattern=TextButtonsString.MANUAL_SEARCH, func=filters.filter_user_move))
async def manual_search(event: Message) -> None:
    
    try:
        # query to db for show peer search is active or not active
        with SessionLocal() as session:

            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()
            
            message = await event.reply(find_user(), buttons=InlineButtons.manual_serach(user.search_peers))
            await event.respond(MANUAL_SEARCH_HELP, reply_to=message, buttons=TextButtons.START_MENU)
    
    finally:
        raise StopPropagation


# NewMessage handler, users search
@client.on(event=NewMessage(pattern=TextButtonsString.USERS_SEARCH, func=filters.filter_user_move))
async def users_search(event: Message) -> None:
    
    try:
        await event.reply(find_user(), buttons=InlineButtons.USERS_SEARCH)
            
    finally:
        raise StopPropagation


# NewMessage handler, users search
@client.on(event=NewMessage(pattern=TextButtonsString.SEARCH_PREMIUM_USERS, func=filters.filter_user_move))
async def premium_users_search(event: Message) -> None:
    
    try:
        await event.reply(find_user(event.message.message), buttons=InlineButtons.select_gender_for_search(SearchBy.MANUAL))
            
    finally:
        raise StopPropagation


# NewMessage handler, users search
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.USER}_([A-Za-z0-9]*)", func=filters.filter_user_move))
async def search_user_with_username(event: Message) -> None:
    
    try:
        
        username = event.message.message.split('_')[-1].strip()
        
        with SessionLocal() as session:

            user = session.query(UserModel).filter_by(username=username).first()

            if not user:
                await event.reply(USER_NOT_FOUND, buttons=TextButtons.START_MENU)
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
                event.chat_id,
                file=profile,
                caption=show_user(user=user, user_self=me, is_chating=is_chating),
                buttons=InlineButtons.show_user(user, me, is_chating)
            )

    except Exception as e:
        print(e)
            
    finally:
        raise StopPropagation


# NewMessage handler, get message for send direct
@client.on(event=NewMessage(incoming=True, func=filters.filter_get_message_send_direct))
async def get_message_send_direct_to_user(event: Message) -> None:

    try:

        text = str(event.message.message)
        
        if not text or event.media or len(text) > DIRECT_CHAR_MAX:
            await event.reply(SEND_DIRECT_MESSAGE_RULES)
            return

        user_step = await get_user_step(event.sender_id)
        username = user_step.anonymous_code
        
        with SessionLocal() as session:

            get_user = session.query(UserModel).filter_by(username=username).first()

            if not get_user:
                await event.reply(USER_NOT_FOUND, buttons=TextButtons.START_MENU)
                await delete_step(event.sender_id)
                return
            
            check_block = session.query(BlockListModel).filter_by(blocker_user_id=get_user.user_id, blocked_user_id=event.sender_id).first()

            if check_block:

                await event.reply(YOU_BLOCKED, buttons=TextButtons.START_MENU)
                await delete_step(event.sender_id)
                return

            me = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            try:
                await client.send_message(
                    entity=PeerUser(get_user.user_id),
                    message=you_have_direct_message(me, text),
                    buttons=InlineButtons.reply_direct_message_to_user(me.username)
                )
            except Exception as e:
                print(e) 
            
            await event.reply(direct_message_sended(get_user), buttons=TextButtons.START_MENU)
            await delete_step(event.sender_id)

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# NewMessage handler, chat
@client.on(event=NewMessage(incoming=True, func=filters.filter_chat))
async def users_chat_manage(event: Message) -> None:

    try:

        user_step = await get_user_step(event.sender_id)
        if not user_step:
            return
        
        get_room = await chat_managment.get_room(user_step.chat_id)

        if not get_room:

            await delete_step(event.sender_id)
            await event.respond(START_MENU, buttons=TextButtons.START_MENU)
            return
        
        another_user = get_room.user_two if event.sender_id == get_room.user_one else get_room.user_one

        with SessionLocal() as session:

            another_user_db = session.query(UserModel).filter_by(user_id=another_user).first()

            if not another_user:
                return

            user = session.query(UserModel).filter_by(user_id=event.sender_id).first()

            if event.message.message:

                text = str(event.message.message)

                if text == TextButtonsString.SHOW_PROFILE or text.startswith(Commands.USER):

                    if text.startswith(Commands.USER):
                        get_user_username = text.split('_')[-1]
                        
                        if get_user_username != another_user_db.username:
                            await event.reply(YOU_CANNOT_USE_COMMAND_IN_CHAT)
                            return

                        event.message.message = f"/{Commands.USER}_{get_user_username}"

                    else:
                        
                        event.message.message = f"{Commands.USER}_{another_user_db.username}"

                    await client.send_message(PeerUser(another_user), USER_SHOWED_YOUR_PROFILE, buttons=TextButtons.chat_buttons(another_user_db.private_chat_status))
                    await search_user_with_username(event)
                    return

                elif text == TextButtonsString.ACTIVE_PRIVATE_CHAT:
                    
                    user.private_chat_status = True
                    session.commit()

                    await event.reply(PRIVATE_CHAT_ACTIVED, buttons=TextButtons.chat_buttons(user.private_chat_status))
                    return

                elif text == TextButtonsString.DEACTIVE_PRIVATE_CHAT:

                    user.private_chat_status = False
                    session.commit()

                    await event.reply(PRIVATE_CHAT_DEACTIVED, buttons=TextButtons.chat_buttons(user.private_chat_status))
                    return

                elif text == TextButtonsString.END_CHAT:

                    await event.reply(quest_for_end_chat(another_user_db), buttons=InlineButtons.end_chat(get_room.chat_id))
                    return
                
                elif text in (Commands.DELETE_MESSAGE_IN_CHAT, TextButtonsString.DELETE_MESSAGE_IN_CHAT) and event.reply_to_msg_id:
                    message = await event.get_reply_message()

                    if not message.from_id:
                        
                        find_message = await chat_managment.get_message(get_room.chat_id, user_sender=event.sender_id, message_id_in_sender_pv=message.id, delete_finded_messages=True)
                        if find_message:
                            message_id_in_geter_pv = find_message[0].message_in_geter_pv
                            try:
                                await client.delete_messages(PeerUser(another_user), message_ids=message_id_in_geter_pv)
                            except:
                                pass
                        
                        await event.delete()
                        await message.delete()
                            
                        
                        return
                
                elif text in Commands.BAN_IN_CHAT:
                    await event.reply(YOU_CANNOT_USE_COMMAND_IN_CHAT)
                    return

            try:

                buttons = TextButtons.chat_buttons(another_user_db.private_chat_status)
                buttons = client.build_reply_markup(buttons)

                input_peer = await client.get_input_entity(another_user)

                reply_to = None

                if event.is_reply:

                    reply_message = await event.get_reply_message()

                    if reply_message:

                        if reply_message.from_id:
                            
                            get_message_in_room = await chat_managment.get_message(
                                chat_id=get_room.chat_id,
                                user_sender=another_user,
                                user_geter=event.sender_id,
                                message_in_getter_pv=reply_message.id,
                            )

                            if get_message_in_room:

                                get_message_in_room = get_message_in_room[0]
                                reply_to = InputReplyToMessage(
                                    reply_to_msg_id=get_message_in_room.message_in_sender_pv,
                                )

                        else:

                            get_message_in_room = await chat_managment.get_message(
                                chat_id=get_room.chat_id,
                                user_sender=event.sender_id,
                                user_geter=another_user,
                                message_id_in_sender_pv=reply_message.id,
                            )
                            
                            if get_message_in_room:

                                get_message_in_room = get_message_in_room[0]
                                reply_to = InputReplyToMessage(
                                    reply_to_msg_id=get_message_in_room.message_in_geter_pv,
                                )

                if event.media:
                    
                    message = await client(SendMediaRequest(
                        peer=InputPeerUser(input_peer.user_id, input_peer.access_hash),
                        media=event.media,
                        message=event.message.message or '',
                        noforwards=user.private_chat_status,
                        reply_markup=buttons,
                        reply_to=reply_to,
                    ))

                else:

                    message = await client(SendMessageRequest(
                        peer=InputPeerUser(input_peer.user_id, input_peer.access_hash), 
                        message=event.message.message, 
                        reply_markup=buttons,
                        noforwards=user.private_chat_status,
                        reply_to=reply_to
                    )
                    )       


                if isinstance(message, UpdateShortSentMessage):
                    message_id = message.id

                elif isinstance(message, Updates):
                    for update in message.updates:
                        if hasattr(update, 'message') and hasattr(update.message, 'id'):
                            message_id = update.message.id
                            break
                    else:
                        return

                else:
                    return

                if message:

                    await chat_managment.add_new_message(get_room.chat_id, event.sender_id, another_user, event.id, message_id)
            
            except Exception as e:
                print(e)

    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# NewMessage handler, delete chat_history
@client.on(event=NewMessage(pattern=fr"(?i)^{Commands.DELETE_CHAT_HISTORY}_(.+)$", func=filters.filter_user_move))
async def delete_user_chat_history(event: Message) -> None:
    
    try:

        chat_id = event.message.message.split('_')[-1].strip()

        user_messages = await chat_managment.get_message(chat_id=chat_id, user_sender=event.sender_id, delete_finded_messages=True)

        if not user_messages:
            await event.reply(DELETE_CHAT_HISTIRY_ERROR)
            return
        
        another_user = user_messages[0].geter
        
        try:
            await client.delete_messages(PeerUser(another_user), message_ids=list(map(lambda message: message.message_in_geter_pv, user_messages)))
        except:
            pass

        await event.respond(CHAT_HISTORY_DELETED)
            
    finally:
        raise StopPropagation


# endregion

# region UpdateMessageReactions handlers

@client.on(Raw(UpdateBotMessageReaction, func=filters.filter_reaction_in_chat))
async def send_reaction_in_user_chats(event: UpdateBotMessageReaction) -> None:

    try:
        
        user_step = await get_user_step(event.actor.user_id)

        message = await chat_managment.get_message(chat_id=user_step.chat_id, message_id_in_sender_pv=event.msg_id)

        if message:

            message = message[0]
            reaction_to = message.message_in_geter_pv

        else:

            message = await chat_managment.get_message(chat_id=user_step.chat_id, message_in_getter_pv=event.msg_id)

            if message:
                message = message[0]
                reaction_to = message.message_in_sender_pv
            else:
                return
        
        get_user = await client.get_input_entity(PeerUser(message.geter))

        await client(SendReactionRequest(
            InputPeerUser(get_user.user_id, get_user.access_hash),
            msg_id=reaction_to,
            reaction=event.new_reactions
        ))


    except Exception as e:
        print(e)

    finally:
        raise StopPropagation


# endregion
