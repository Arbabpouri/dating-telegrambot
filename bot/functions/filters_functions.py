# region imports

from models import UserModel
from settings.database import SessionLocal
from functions.step_functions import get_user_step, Parts
from buttons.inline_buttons import InlineButtonsData


# endregion


async def user_is_admin(user_id: int) -> bool:
    
    with SessionLocal() as session:
        return bool(session.query(UserModel).filter_by(user_id=int(user_id), is_admin=True).first())
    
    
# region rules

async def filter_user_move(event) -> bool:
    return event.is_private and not await get_user_step(event.sender_id)

async def filter_admin_move(event) -> bool:
    return (
        event.is_private and
        await user_is_admin(user_id=event.sender_id) and 
        not await get_user_step(event.sender_id)
    )

async def filter_show_bot_stats(event) -> bool:
    return (
        (event.is_private or event.is_group) and
        await user_is_admin(user_id=event.sender_id) and 
        not await get_user_step(event.sender_id)
    )

async def filter_add_admin(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        user_step and
        user_step.step == Parts.ADD_ADMIN and 
        await user_is_admin(event.sender_id)
    )
    
async def filter_del_admin(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.DELETE_ADMIN and 
        await user_is_admin(event.sender_id)
    )

async def filter_set_rule(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.CHANGE_RULES_TEXT and 
        await user_is_admin(event.sender_id)
    )

async def filter_set_help(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.CHANGE_HELP_TEXT and 
        await user_is_admin(event.sender_id)
    )
    
async def filter_set_support_channel(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.CHANGE_SUPPORT_CHANNEL and 
        await user_is_admin(event.sender_id)
    )
    
async def filter_set_referral_bonus(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.CHANGE_REFERRAL_BONUS and 
        await user_is_admin(event.sender_id)
    )
    
async def filter_set_entry_prize(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.CHANGE_ENTERY_PRIZE and 
        await user_is_admin(event.sender_id)
    )
    
async def filter_add_channel(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.ADD_CHANNEL and 
        await user_is_admin(event.sender_id)
    )  

async def filter_delete_channel(event) -> bool:
    return bool(
        str(event.data.decode()).startswith(InlineButtonsData.DELETE_CHANNEL.decode()) and 
        await filter_admin_move(event)
    )

async def filter_get_message_send_users(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.SEND_TO_USERS and 
        await user_is_admin(event.sender_id)
    )

async def filter_get_user_send(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.SEND_TO_USER and 
        await user_is_admin(event.sender_id)
    )
    
async def filter_get_message_send_user(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.GET_MESSAGE_SEND_TO_USER and 
        await user_is_admin(event.sender_id)
    )

async def filter_ban_user(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.BAN_USER and 
        await user_is_admin(event.sender_id)
    )

async def filter_unban_user(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.UNBAN_USER and 
        await user_is_admin(event.sender_id)
    )
    
async def filter_user_info(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return bool(
        user_step and
        user_step.step == Parts.SHOW_USER_INFO and 
        await user_is_admin(event.sender_id)
    )

async def filter_get_gender(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.GET_GENDER
    )

async def filter_get_age(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.GET_AGE
    )

async def filter_get_province(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.GET_PROVINCE
    )

async def filter_get_city(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.GET_CITY
    )

async def filter_get_name(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.GET_NAME
    )

async def filter_silent_modes(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.SILENT_FOR_MIN.decode()) and 
        await filter_user_move(event)
    )

async def filter_show_likers(event) -> bool:
    return bool(
        str(event.data.decode()).startswith(InlineButtonsData.SHOW_LIKERS.decode()) and 
        await filter_user_move(event)
    )

async def filter_show_followings(event) -> bool:
    return bool(
        str(event.data.decode()).startswith(InlineButtonsData.SHOW_FOLLOWINGS.decode()) and 
        await filter_user_move(event)
    )

async def filter_show_followers(event) -> bool:
    return bool(
        str(event.data.decode()).startswith(InlineButtonsData.SHOW_FOLLOWERS.decode()) and 
        await filter_user_move(event)
    )

async def filter_show_chat_history(event) -> bool:
    return bool(
        str(event.data.decode()).startswith(InlineButtonsData.SHOW_CHAT_HISTORY.decode()) and 
        await filter_user_move(event)
    )

async def filter_show_blocks(event) -> bool:
    return bool(
        str(event.data.decode()).startswith(InlineButtonsData.SHOW_BLOCKS.decode()) and 
        await filter_user_move(event)
    )

async def filter_change_name(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.CHANGE_NAME
    )

async def filter_change_age(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.CHANGE_AGE
    )

async def filter_change_profile_image(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.CHANGE_PROFILE_IMAGE
    )

async def filter_change_gender(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.CHANGE_GENDER
    )

async def filter_change_username(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.GET_USERNAME
    )

async def filter_change_province(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.CHANGE_PROVINCE
    )

async def filter_change_city(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.CHANGE_CITY
    )

async def filter_change_gps(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.CHANGE_GPS
    )

async def filter_send_anoneymouse_message(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.ANONYMOUSE_CHAT
    )

async def filter_send_anoneymouse_message_reply(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.GET_ANONYMOUS_MESSAGE_REPLY
    )

async def filter_show_anonymous_message(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.SHOW_ANONYMOUS_MESSAGE.decode()) and 
        await filter_user_move(event)
    )

async def filter_reply_anonymous_message(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.REPLY_ANONYMOUS_MESSAGE.decode()) and 
        await filter_user_move(event)
    )

async def filter_like_user(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        str(event.data.decode()).startswith(InlineButtonsData.LIKE.decode()) and 
        (not user_step or user_step.step == Parts.CHAT)
    )

async def filter_dislike_user(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        str(event.data.decode()).startswith(InlineButtonsData.DISLIKE.decode()) and 
        (not user_step or user_step.step == Parts.CHAT)
    )

async def filter_follow_user(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        str(event.data.decode()).startswith(InlineButtonsData.FOLLOW.decode()) and 
        (not user_step or user_step.step == Parts.CHAT)
    )

async def filter_unfollow_user(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        str(event.data.decode()).startswith(InlineButtonsData.UNFOLLOW.decode()) and 
        (not user_step or user_step.step == Parts.CHAT)
    )

async def filter_block_user(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        str(event.data.decode()).startswith(InlineButtonsData.BLOCK_USER.decode()) and 
        (not user_step or user_step.step == Parts.CHAT)
    )

async def filter_unblock_user(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        str(event.data.decode()).startswith(InlineButtonsData.UNBLOCK_USER.decode()) and 
        (not user_step or user_step.step == Parts.CHAT)
    )

async def filter_send_gift_to_user(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.SEND_GIFT.decode()) and 
        await filter_user_move(event)
    )

async def filter_send_chat_request_to_user(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.SEND_CHAT_REQUEST.decode()) and 
        await filter_user_move(event)
    )

async def filter_send_direct_message_to_user(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.SEND_DIRECT_MESSAGE.decode()) and 
        await filter_user_move(event)
    )

async def filter_reply_direct_message_to_user(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.REPLY_DIRECT_MESSAGE.decode()) and 
        await filter_user_move(event)
    )

async def filter_show_reports_items(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.REPORT_USER.decode()) and 
        await filter_user_move(event)
    )

async def filter_select_reports_items(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.REPORT_USER_ITEM.decode()) and 
        await filter_user_move(event)
    )

async def filter_acc_send_chat_request_to_user(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.ACC_CHAT_REQUEST.decode()) and 
        await filter_user_move(event)
    )

async def filter_reject_send_chat_request_to_user(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.REJECT_CHAT_REQUEST.decode()) and 
        await filter_user_move(event)
    )

async def filter_get_message_send_direct(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.GET_DIRECT_MESSAGE
    )

async def filter_select_search_by(event) -> bool:
    return bool(
        str(event.data.decode()).startswith(InlineButtonsData.SELECT_SEARCH_BY.decode()) and 
        await filter_user_move(event)
    )

async def filter_show_search_by(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.SEARCH_BY.decode()) and 
        await filter_user_move(event)
    )

async def filter_advanced_search_select_gender(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.SELECT_GENDER_ADVANCED_SEARCH.decode()) and 
        await filter_user_move(event)
    )
    
async def filter_advanced_select_province(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.SELECT_PROVINCE_ADVANCED_SEARCH.decode()) and 
        await filter_user_move(event)
    )
   
async def filter_advanced_search_select_ages(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.SELECT_AGE_ADVANCED_SEARCH.decode()) and 
        await filter_user_move(event)
    )

async def filter_advanced_search_select_last_seen(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.SELECT_LAST_SEEN_ADVANCED_SEARCH.decode()) and 
        await filter_user_move(event)
    )

async def filter_advanced_search(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.ADVANCED_SEARCH_PAGES.decode()) and 
        await filter_user_move(event)
    )

async def filter_set_notif(event) -> bool:
    data = str(event.data.decode())
    return (
        (
            data.startswith(InlineButtonsData.IF_CHAT_ENDED_SEND_NOTIF.decode()) or
            data.startswith(InlineButtonsData.IF_ONLINED_SEND_NOTIF.decode())
        ) and 
        await filter_user_move(event)
    )

async def filter_search_chat(event) -> bool:
    return (
        str(event.data.decode()).startswith(InlineButtonsData.SEARCH_CHAT.decode()) and 
        await filter_user_move(event)
    )

async def filter_chat(event) -> bool:
    user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        user_step and
        user_step.step == Parts.CHAT
    )

async def filter_acc_end_chat(event) -> bool:

    # user_step = await get_user_step(event.sender_id)
    return (
        event.is_private and
        # user_step and
        # user_step.step == Parts.CHAT and
        str(event.data.decode()).startswith(InlineButtonsData.ACC_END_CHAT.decode())
    )

async def filter_reaction_in_chat(event) -> bool:

    try:
    
        user_step = await get_user_step(event.actor.user_id)
        return (
            user_step and
            user_step.step == Parts.CHAT
        )

    except:
        return False

async def filter_show_user_profile(event) -> bool:
    return (
        event.is_channel and
        str(event.data.decode()).startswith(InlineButtonsData.SHOW_USER_PROFILE.decode()) and
        await user_is_admin(event.sender_id)
    )

async def filter_acc_user_report(event) -> bool:
    return (
        event.is_channel and
        str(event.data.decode()).startswith(InlineButtonsData.ACC_REPORT.decode()) and
        await user_is_admin(event.sender_id)
    )

async def filter_reject_user_report(event) -> bool:
    return (
        event.is_channel and
        str(event.data.decode()).startswith(InlineButtonsData.REJECT_REPORT.decode()) and
        await user_is_admin(event.sender_id)
    )


# endregion
