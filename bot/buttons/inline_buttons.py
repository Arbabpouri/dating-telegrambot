from datetime import datetime
from telethon import Button
from enum import IntEnum, unique
from typing import Optional
from settings.config import AGE_MIN, AGE_MAX, COIN_PLANS
from settings.database import SessionLocal, ChannelModel, UserModel, LikeModel, FollowModel, BlockListModel, Genders, ProvinceModel

# region information

# Reports Items
@unique
class ReportsItems(IntEnum):
    ADVERTISING = 0
    MEDIA_18 = 1
    NUISANCE = 2
    BROARCAST_INFORMATIONS = 3
    MEDIA_MESSAGE_18_IN_PROFILE = 4
    WRONG_GENDER = 5
    OTHERS = 6


# Search By (Age, Genders, ...)
@unique
class SearchBy(IntEnum):
    PROVINCE = 0
    MANUAL = 1
    AGE = 2
    NEW_USERS = 3
    NO_BUSY = 4
    NEAR_USERS = 5


# Advanced Search Items
@unique
class AdvancedSearchLastSeenRecentlyItem(IntEnum):
    LAST_SEEN_ALL = 0
    LAST_SEEN_1_HOURS_AGO = 1
    LAST_SEEN_6_HOURS_AGO = 2
    LAST_SEEN_1_DAY_AGO = 3
    LAST_SEEN_3_DAY_AGO = 4
    LAST_SEEN_7_DAY_AGO = 5


# Advanced Search order by
@unique
class AdvancedSearchOrderBy(IntEnum):
    NEAR_USERS = 1
    LAST_SEEN_RECENTLY = 2
    MAX_AGE = 3
    MIN_AGE = 4
    ONLY_ONLINE_NO_BUSY = 5


# all backs enum, using for InlineButtons.back_to
@unique
class BackToEnum(IntEnum):
    ADMIN_PANEL = 0
    ADMIN_SETTING = 1
   
# endregion


# region buttons

# All Inline Query Data
class InlineQuery:
    SHOW_LIKERS = "SHOW_LIKERS"
    SHOW_FOLLOWERS = "SHOW_FOLLOWERS"
    SHOW_FOLLOWINGS = "SHOW_FOLLOWINGS"
    SHOW_CHAT_HISTORY = "SHOW_CHAT_HISTORY"
    SHOW_BLOCKS = "SHOW_BLOCKS"


# All Inline Button Data
class InlineButtonsData:
    
    CANCEL_END_CHAT = b"CANCEL_END_CHAT"
    CANCEL_SEARCH = b"CANCEL_SEARCH"
    PEERS_SEARCH = "PEERS_SEARCH"
    ADVANCED_SEARCH = b"ADVANCED_SEARCH"
    ACC_DELETE_ACCOUNT = b"ACC_DELETE_ACCOUNT"
    REJECT_DELETE_ACCOUNT = b"REJECT_DELETE_ACCOUNT"
    GET_GPS = b"GET_GPS"
    BOT_STATS = b"BOT_STATS"
    ADMIN_SETTING_PANEL = b"ADMIN_SETTING_PANEL"
    USER_SETTING_PANEL = b"USER_SETTING_PANEL"
    CHANNEL_PANEL = b"CHANNEL_PANEL"
    SEND_PANEL = b"SEND_PANEL"
    CHANGE_CONFIGS = b"CHANGE_CONFIGS"
    ADD_ADMIN = b"ADD_ADMIN"
    DELETE_ADMIN = b"DELETE_ADMIN"
    SHOW_ADMINS = b"SHOW_ADMIN"
    ADD_CHANNEL = b"ADD_CHANNEL"
    DELETE_CHANNEL = b"DELETE_CHANNEL_"
    SEND_TO_USER = b"SEND_TO_USER"
    SEND_TO_USERS = b"SEND_TO_USERS"
    BAN_USER = b"BAN_USER"
    UNBAN_USER = b"UNBAN_USER"
    SHOW_USER_INFO = b"SHOW_USER_INFO"
    CHANGE_RULES_TEXT = b"CHANGE_RULES_TEXT"
    CHANGE_HELP_TEXT = b"CHANGE_HELP_TEXT"
    CHANGE_ENTERY_PRIZE = b"CHANGE_ENTERY_PRIZE"
    CHANGE_SUPPORT_CHANNEL = b"CHANGE_SUPPORT_CHANNEL"
    CHANGE_REFERRAL_BONUS = b"CHANGE_REFERRAL_BONUS"
    JOINED_IN_CHANNEL = b"JOINED_IN_CHANNEL_"
    BACK_TO_ADMIN = b"BACK_TO_ADMIN"
    BACK_TO_ADMIN_SETTING = b"BACK_TO_ADMIN_SETTING"
    CANCEL_ADMIN = b"CANCEL_ADMIN"
    CANCEL_USER = b"CANCEL_USER"
    EDIT_ACCOUNT = b"EDIT_ACCOUNT"
    EDIT_USERNAME = b"EDIT_USERNAME"
    SHOW_LIKERS = b"SHOW_LIKERS"
    LOCATION = b"LOCATION"
    FRIENDS = b"FRIENDS"
    DELETE_ACCOUNT = b"DELETE_ACCOUNT"
    RECENT_CONVERSATIONS = b"RECENT_CONVERSATIONS"
    PRIVATE_CHAT_STATUS = b"PRIVATE_CHAT_STATUS"
    LIKE_STATUS = b"LIKE_STATUS"
    CHANGE_NAME = b"CHANGE_NAME"
    CHANGE_PROFILE_IMAGE = b"CHANGE_PROFILE_IMAGE"
    CHANGE_CITY = b"CHANGE_CITY"
    CHANGE_AGE = b"CHANGE_AGE"
    CHANGE_GENDER = b"CHANGE_GENDER"
    COMPLETE_PROFILE = b"COMPLETE_PROFILE"
    SILENT_FOR_MIN = b"SILENT_FOR_MIN_"
    SHOW_LIKERS = b"SLIKERS_"
    SHOW_FOLLOWINGS = b"SFOLLOWINGS_"
    SHOW_FOLLOWERS = b"SFOLLOWERS_"
    SHOW_CHAT_HISTORY = b"SCH_"
    SHOW_BLOCKS = b"SHOW_BLOCKS_"
    SHOW_ANONYMOUS_MESSAGE = b"SAM_"
    REPLY_ANONYMOUS_MESSAGE = b"RAM_"
    CANCEL_SILENT = b"CANCEL_SILENT"
    FOLLOW = b"FO_"
    UNFOLLOW = b"UNFO_"
    IF_ONLINED_SEND_NOTIF = b"IOSN_"
    IF_CHAT_ENDED_SEND_NOTIF = b"ICESN_"
    SEND_DIRECT_MESSAGE = b"SDM_"
    REPORT_USER = b"R_USER_"
    BLOCK_USER = b"B_USER_"
    UNBLOCK_USER = b"UNB_USER_"
    SEND_GIFT = b"SEND_GIFT_"
    LIKE = b"LIKE_"
    DISLIKE = b"DISLIKE_"
    SEND_CHAT_REQUEST = b"SCR_"
    ACC_CHAT_REQUEST = b"ACR_"
    REJECT_CHAT_REQUEST = b"RCR_"
    REPLY_DIRECT_MESSAGE = b"RDM_"
    REPORT_USER_ITEM = b"RUI_"
    SELECT_SEARCH_BY = b"SSB_"
    SEARCH_BY = b"SB_"
    SELECT_GENDER_ADVANCED_SEARCH = b"SELECT_GENDER_ADVANCED_SEARCH_"
    GET_AGE_RANGE_ADVANCED_SEARCH = b"GET_AGE_RANGE_ADVANCED_SEARCH"
    SELECT_PROVINCE_ADVANCED_SEARCH = b"SPAS_"
    SELECT_AGE_ADVANCED_SEARCH = b"SAAS_"
    SELECT_LAST_SEEN_ADVANCED_SEARCH = b"SLSAS_"
    ADVANCED_SEARCH_PAGES = b"ASP_"
    SEARCH_CHAT = b"S_CHAT_"
    ACC_END_CHAT = b"AE_CHAT_"
    SHOW_USER_PROFILE = b"SHOW_USER_PROFILE_"
    ACC_REPORT = b"ACC_REPORT_"
    REJECT_REPORT = b"REJECT_REPORT"
    BUY_COIN_WITH_STARTS = b"BUY_COIN_WITH_STARTS_"

    buy_coin_with_starts = lambda plan_id: f"{InlineButtonsData.BUY_COIN_WITH_STARTS.decode()}{plan_id}".encode()
    acc_report = lambda user_id: f"{InlineButtonsData.ACC_REPORT.decode()}{user_id}".encode()
    show_user_profile = lambda user_id: f"{InlineButtonsData.SHOW_USER_PROFILE.decode()}{user_id}".encode()
    acc_end_chat = lambda chat_id: f"{InlineButtonsData.ACC_END_CHAT.decode()}{chat_id}".encode()
    search_chat = lambda gender: f"{InlineButtonsData.SEARCH_CHAT.decode()}{gender}".encode()
    advanced_search_pages = lambda search_message_id, order_by, page: f"{InlineButtonsData.ADVANCED_SEARCH_PAGES.decode()}{search_message_id}_{order_by}_{page}".encode()
    select_last_seen_advanced_search = lambda last_seen_plan: f"{InlineButtonsData.SELECT_LAST_SEEN_ADVANCED_SEARCH.decode()}{last_seen_plan}".encode()
    select_age_advanced_search = lambda age: f"{InlineButtonsData.SELECT_AGE_ADVANCED_SEARCH.decode()}{age}".encode()
    select_province_advanced_search = lambda province_id: f"{InlineButtonsData.SELECT_PROVINCE_ADVANCED_SEARCH.decode()}{province_id}".encode()
    select_gender_advanced_search = lambda gender: f"{InlineButtonsData.SELECT_GENDER_ADVANCED_SEARCH.decode()}{gender}".encode()
    search_by = lambda search_type, gender, page: f"{InlineButtonsData.SEARCH_BY.decode()}{search_type}_{gender}_{page}".encode()
    select_search_by = lambda search_type: f"{InlineButtonsData.SELECT_SEARCH_BY.decode()}{search_type}".encode()
    report_user_item = lambda username, item: f"{InlineButtonsData.REPORT_USER_ITEM.decode()}{username}_{item}".encode()
    reply_direct_message = lambda username: f"{InlineButtonsData.REPLY_DIRECT_MESSAGE.decode()}{username}".encode()
    reject_chat_request = lambda username: f"{InlineButtonsData.REJECT_CHAT_REQUEST.decode()}{username}".encode()
    acc_chat_request = lambda username, time_limit: f"{InlineButtonsData.ACC_CHAT_REQUEST.decode()}{username}_{time_limit}".encode()
    send_chat_request = lambda username: f"{InlineButtonsData.SEND_CHAT_REQUEST.decode()}{username}".encode()
    follow = lambda username: f"{InlineButtonsData.FOLLOW.decode()}{username}".encode()
    unfollow = lambda username: f"{InlineButtonsData.UNFOLLOW.decode()}{username}".encode()
    if_onlined_send_notif = lambda username: f"{InlineButtonsData.IF_ONLINED_SEND_NOTIF.decode()}{username}".encode()
    if_chat_ended_send_notif = lambda username: f"{InlineButtonsData.IF_CHAT_ENDED_SEND_NOTIF.decode()}{username}".encode()
    send_direct_message = lambda username: f"{InlineButtonsData.SEND_DIRECT_MESSAGE.decode()}{username}".encode()
    report_user = lambda username: f"{InlineButtonsData.REPORT_USER.decode()}{username}".encode()
    block_user = lambda username: f"{InlineButtonsData.BLOCK_USER.decode()}{username}".encode()
    unblock_user = lambda username: f"{InlineButtonsData.UNBLOCK_USER.decode()}{username}".encode()
    send_gift = lambda username: f"{InlineButtonsData.SEND_GIFT.decode()}{username}".encode()
    like = lambda username: f"{InlineButtonsData.LIKE.decode()}{username}".encode()
    dislike = lambda username: f"{InlineButtonsData.DISLIKE.decode()}{username}".encode()
    reply_anonymous_message = lambda chat_id: f"{InlineButtonsData.REPLY_ANONYMOUS_MESSAGE.decode()}{chat_id}".encode()
    show_anonymous_message = lambda chat_id: f"{InlineButtonsData.SHOW_ANONYMOUS_MESSAGE.decode()}{chat_id}".encode()
    show_blocks = lambda page: f"{InlineButtonsData.SHOW_BLOCKS.decode()}{page}".encode()
    show_chat_history = lambda page: f"{InlineButtonsData.SHOW_CHAT_HISTORY.decode()}{page}".encode()
    show_followings = lambda page: f"{InlineButtonsData.SHOW_FOLLOWINGS.decode()}{page}".encode()
    show_followers = lambda page: f"{InlineButtonsData.SHOW_FOLLOWERS.decode()}{page}".encode()
    show_likers = lambda page: f"{InlineButtonsData.SHOW_LIKERS.decode()}{page}".encode()
    silent_for_min = lambda min: f"{InlineButtonsData.SILENT_FOR_MIN.decode()}{min}".encode()
    delete_channel = lambda channel_id: f"{InlineButtonsData.DELETE_CHANNEL.decode()}{channel_id}".encode()
    joined_in_channel = lambda user_id: f"{InlineButtonsData.JOINED_IN_CHANNEL.decode()}{user_id}".encode()
    

# All Inline Button Text
class InlineButtonString:

    CANCEL_END_CHAT = "🤦🏻‍♂️ نه دستم خورد"
    ACC_END_CHAT = "❌ آره چت رو ببند"
    CANCEL_SEARCH = "لغو جست و جو"
    ORDER_BY_NEAR_USERS = "فاصله نزدیک"
    ORDER_BY_LAST_SEEN_RECENTLY = "تاریخ انلاین بودن"
    ORDER_BY_MAX_AGE = "بیشترین سن"
    ORDER_BY_MIN_AGE = "کمترین سن"
    ORDER_BY_ONLY_ONLINE_NO_BUSY = "فقط آنلاین های بدون چت"
    LAST_SEEN_ALL = "همه وقت"
    LAST_SEEN_1_HOURS_AGO = "یک ساعت قبل"
    LAST_SEEN_6_HOURS_AGO = "شش ساعت قبل"
    LAST_SEEN_1_DAY_AGO = "یک روز قبل"
    LAST_SEEN_3_DAY_AGO = "سه روز قبل"
    LAST_SEEN_7_DAY_AGO = "هفت روز قبل"
    SELECT_ALL = "🏘 انتخاب همه"
    GET_AGE_RANGE_ADVANCED_SEARCH = "➡️ مرحله بعدی"
    REPLY_DIRECT_MESSAGE = "✏️ پاسخ پیام"
    ACC_CHAT_REQUEST = "قبول کردن درخواست ✅"
    REJECT_CHAT_REQUEST = "رد کردن درخواست ❌"
    CANCEL_SILENT = "غیر فعال کردن 🤐"
    ACC = "تایید ✅"
    REJECT = "رد ❌"
    GET_GPS = "✏️ ثبت موقعیت GPS"
    CHANGE_NAME = "📝تغییر نام"
    CHANGE_PROFILE_IMAGE = "🏞تغییر عکس پروفایل"
    CHANGE_CITY = "🏘تغییر شهر"
    CHANGE_AGE = "🔢تغییر سن"
    CHANGE_GENDER = "👫تغییر جنسیت"
    FOLLOWERS = "👫 اونایی که فالوم کردن"
    FOLLOWINGS = "👫 اونایی که فالو کردم"
    SHOW_BOX = "⚡️ نمایش به صورت کشویی ☑️"
    BACK_PAGE = "⏪ صفحه قبل"
    NEXT_PAGE = "⏩ صفحه بعدی"
    SILENT_FOR_30_MIN = "🔕 بیصدا تا نیم ساعت"
    SILENT_FOR_60_MIN = "🔕 بیصدا تا یک ساعت"
    SILENT_FOR_1_DAY = "🔕 بیصدا تا یک روز"
    COMPLETE_PROFILE = "🔥 تکمیل پروفایل و دریافت سکه رایگان 🔥"
    BOT_STATS = "👥|امار ربات|👥"
    ADMIN_SETTING_PANEL = "👨🏻‍💻|مدیریت ادمین|🧑🏻‍💻"
    USER_SETTING_PANEL = "👀|مدیریت کاربران|👀"
    CHANNEL_PANEL = "🔐|مدیریت کانال ها|🔐"
    SEND_PANEL = "📨|بخش ارسال|📨"
    CHANGE_CONFIGS = "⚙️|تنظیمات|⚙️"
    ADD_ADMIN = "➕| افزودن ادمین"
    DELETE_ADMIN = "➖| حذف ادمین"
    SHOW_ADMINS = "👁| مشاهده ادمین ها"
    ADD_CHANNEL = "➕| افزودن کانال"
    DELETE_CHANNEL = "➖| حذف کانال"
    SEND_TO_USER = "✍🏻|پیام به کاربر|👤"
    SEND_TO_USERS = "✍🏻|پیام به کاربران|👥"
    BAN_USER = "❌| بن کردن کاربر"
    UNBAN_USER = "✅|  انبن کردن کاربر"
    SHOW_USER_INFO = "👀| مشخصات کاربر"
    CHANGE_RULES_TEXT = "⚙️| تغییر متن قوانین"
    CHANGE_HELP_TEXT = "⚙️| تغییر متن راهنما"
    CHANGE_ENTERY_PRIZE = "⚙️| تغییر هدیه استارت"
    CHANGE_SUPPORT_CHANNEL = "⚙️| تغییر کانال اعتماد"
    CHANGE_REFERRAL_BONUS = "⚙️| تغییر هزینه زیرمجموعه"
    JOINED_IN_CHANNEL = "تایید عضویت ✅"
    BACK = "📍 | بازگشت"
    CHANCE_SEARCH = "🎲 جست و جوی شانسی"
    BOY_SEARCH = "🙋🏻‍♂️ جست و جوی پسر"
    GIRL_SEARCH = "🙋🏻‍♀️ جست و جوی دختر"
    PEERS = "👥 هم سن ها"
    FELLOW_PROVINCE = "هم استانی ها 🇮🇷"
    ADVANCED_SEARCH = "🔎 جست و جوی پیشرفته 🔍"
    NEW_USERS = "کاربران جدید 🆕"
    NOT_BUSY = "بدون چت ها 🌠"
    NEAR_USERS = "📍 افراد نزدیک 📍"
    ONLY_BOY = "فقط 🤴 پسر باشه"
    ONLY_GIRL = "فقط 👸 دختر باشه"
    BOTH_GENDERS = "همه رو نشون بده 👫"
    MY_ACCOUNT = "👤 پروفایل من"
    EDIT_ACCOUNT = "📝 ویرایش پروفایل"
    EDIT_USERNAME = "🖋 تغییر یوزرنیم"
    SHOW_LIKERS = "❤ مشاهده لایک کننده ها"
    BLOCK_LIST = "🚫 بلاک لیست ❗️"
    LOCATION = "📌 موقعیت مکانی"
    FRIENDS = "👫 دوستان"
    DELETE_ACCOUNT = "❌ دیلیت اکانت"
    RECENT_CONVERSATIONS = "👥 گفت و گو های اخیر"
    ACTIVE = "✅ فعال"
    DEACTIVE = "❌ غیر فعال"
    SHOW_ANONYMOUS_MESSAGE = "👀 مشاهده پیام"
    REPLY_ANONYMOUS_MESSAGE = "✍️ پاسخ"
    FOLLOW = "🚶‍♂️ دنبال کردن"
    UNFOLLOW = "🚶‍♂️🚫 دنبال نکردن"
    IF_ONLINED_SEND_NOTIF = "🔊 آنلاین شد خبرم کن"
    IF_CHAT_ENDED_SEND_NOTIF = "🔊 چتش تموم خبرم کن"
    SEND_DIRECT_MESSAGE = "📨 ارسال پیام دایرکت"
    REPORT_USER = "⛔️ گزارش کردن"
    BLOCK_USER = "🚫 بلاک"
    UNBLOCK_USER = "✅ آنبلاک"
    SEND_GIFT = "🎁 هدیه به کاربر"
    SEND_CHAT_REQUEST = "💬 درخواست چت"
    

    @staticmethod
    def like_dislike(like_num: int, liked: Optional[bool] = True) -> str:
        return f"Like {'❤️' if liked else '🤍'} {like_num}"
    
    @staticmethod
    def private_chat(is_active: Optional[bool] = True) -> str:
        return f"🔐 چت خصوصی ({InlineButtonString.ACTIVE if is_active else InlineButtonString.DEACTIVE})"
    
    @staticmethod
    def like(is_active: Optional[bool] = True) -> str:
        return f"لایک ({InlineButtonString.ACTIVE if is_active else InlineButtonString.DEACTIVE})"

    @staticmethod
    def reports_items(item: int) -> str:
        
        match (item):

            case ReportsItems.ADVERTISING:
                return "تبلیغ ربات و کانال"
            
            case ReportsItems.MEDIA_18:
                return "محتوای غیر اخلاقی"
            
            case ReportsItems.NUISANCE:
                return "ایجاد مزاحمت"
            
            case ReportsItems.BROARCAST_INFORMATIONS:
                return "پخش شماره موبایل و اطلاعات شخصی"
            
            case ReportsItems.MEDIA_MESSAGE_18_IN_PROFILE:
                return "کلمات یا عکس غیر اخلاقی در پروفایل"
            
            case ReportsItems.WRONG_GENDER:
                return "جنسیت اشتباه"
            
            case ReportsItems.OTHERS:
                return "سایر موارد (ارسال توضیح)"
            
            case _:
                return "گزارش"

    @staticmethod
    def peers_search(is_active: bool) -> str:
        return f"👤 جست و جوی همسن : {'✅' if is_active else '❌'}"

    @staticmethod
    def buy_coin_with_stars(stars_num: int, coin_num: int) -> str:
        return f"🌟 {stars_num} استارز - {coin_num} سکه"


# All Inline Button
class InlineButtons:
    
    @staticmethod
    async def channels_panel(channels: list[ChannelModel]):
        
        buttons = []
        
        for channel in channels:
            buttons.append(
                (
                    Button.inline(text=InlineButtonString.DELETE_CHANNEL, data=InlineButtonsData.delete_channel(channel.channel_id)),
                    Button.url(text=channel.channel_name, url=channel.channel_url),
                )
            )

        buttons.append(
            (
                Button.inline(text=InlineButtonString.ADD_CHANNEL, data=InlineButtonsData.ADD_CHANNEL),
            )
        )
        
        buttons.append(
            (
                InlineButtons.back_to(BackToEnum.ADMIN_PANEL),
            )
        )
        return buttons

    @staticmethod
    def check_joined(user_id: int | None = None):
        return Button.inline(text=InlineButtonString.JOINED_IN_CHANNEL, data=InlineButtonsData.joined_in_channel(user_id))
        
    @staticmethod
    def back_to(back_to: BackToEnum):
        
        match (back_to):
            
            case BackToEnum.ADMIN_PANEL:
                text = InlineButtonString.BACK
                data = InlineButtonsData.BACK_TO_ADMIN
                
            case BackToEnum.ADMIN_SETTING:
                text = InlineButtonString.BACK
                data = InlineButtonsData.BACK_TO_ADMIN_SETTING
            
            case _:
                text = InlineButtonString.BACK
                data = None
                
        
        return Button.inline(text=text, data=data)

    @staticmethod
    def manual_serach(peer_search: Optional[bool] = False):
        return (
            (
                Button.inline(text=InlineButtonString.CHANCE_SEARCH, data=InlineButtonsData.search_chat(Genders.ALL)),
            ),
            (
                Button.inline(text=InlineButtonString.BOY_SEARCH, data=InlineButtonsData.search_chat(Genders.MALE)),
                Button.inline(text=InlineButtonString.GIRL_SEARCH, data=InlineButtonsData.search_chat(Genders.FEMALE)),
            ),
            (
                Button.inline(text=InlineButtonString.peers_search(peer_search), data=InlineButtonsData.PEERS_SEARCH),
            ),
        )

    @staticmethod
    def my_profile(like_status: bool, private_chat_status: bool):
        
        return (
            
            (
                Button.inline(text=InlineButtonString.EDIT_USERNAME, data=InlineButtonsData.EDIT_USERNAME),
                Button.inline(text=InlineButtonString.EDIT_ACCOUNT, data=InlineButtonsData.EDIT_ACCOUNT),    
            ),
            (
                Button.inline(text=InlineButtonString.SHOW_LIKERS, data=InlineButtonsData.show_likers(1)),
                Button.inline(text=InlineButtonString.like(is_active=like_status), data=InlineButtonsData.LIKE_STATUS),    
            ),
            (
                Button.inline(text=InlineButtonString.BLOCK_LIST, data=InlineButtonsData.show_blocks(1)),
                Button.inline(text=InlineButtonString.RECENT_CONVERSATIONS, data=InlineButtonsData.show_chat_history(1)),    
            ),
            (
                Button.inline(text=InlineButtonString.LOCATION, data=InlineButtonsData.LOCATION),
                Button.inline(text=InlineButtonString.FRIENDS, data=InlineButtonsData.FRIENDS),    
            ),
            (
                Button.inline(text=InlineButtonString.private_chat(is_active=private_chat_status), data=InlineButtonsData.PRIVATE_CHAT_STATUS),
            ),
            (
                Button.inline(text=InlineButtonString.DELETE_ACCOUNT, data=InlineButtonsData.DELETE_ACCOUNT),
            ),
        )

    @staticmethod
    def show_likers(number: int, is_end: Optional[bool] = True):
        buttons = []
        back_next_buttons = []
        
        if number > 1:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.BACK_PAGE, data=InlineButtonsData.show_likers(number - 1))
            )
        
        if not is_end:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.NEXT_PAGE, data=InlineButtonsData.show_likers(number + 1)),    
            )
        
        if back_next_buttons:
            buttons.append(back_next_buttons)
        
        # buttons.append(
        #     (
        #         Button.switch_inline(text=InlineButtonString.SHOW_BOX, query=InlineQuery.SHOW_LIKERS, same_peer=True),
        #     )
        # )
                            
        return buttons if buttons else None

    @staticmethod
    def show_followers(number: int, is_end: Optional[bool] = True):
        buttons = []
        back_next_buttons = []
        
        if number > 1:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.BACK_PAGE, data=InlineButtonsData.show_followers(number - 1))
            )
        
        if not is_end:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.NEXT_PAGE, data=InlineButtonsData.show_followers(number + 1)),    
            )
        
        if back_next_buttons:
            buttons.append(back_next_buttons)
        
        # buttons.append(
        #     (
        #         Button.switch_inline(text=InlineButtonString.SHOW_BOX, query=InlineQuery.SHOW_FOLLOWERS, same_peer=True),
        #     )
        # )
                            
        return buttons if buttons else None

    @staticmethod
    def show_followings(number: int, is_end: Optional[bool] = True):
        buttons = []
        back_next_buttons = []
        
        if number > 1:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.BACK_PAGE, data=InlineButtonsData.show_followings(number - 1))
            )
        
        if not is_end:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.NEXT_PAGE, data=InlineButtonsData.show_followings(number + 1)),    
            )
        
        if back_next_buttons:
            buttons.append(back_next_buttons)
        
        # buttons.append(
        #     (
        #         Button.switch_inline(text=InlineButtonString.SHOW_BOX, query=InlineQuery.SHOW_FOLLOWINGS, same_peer=True),
        #     )
        # )
                            
        return buttons if buttons else None

    @staticmethod
    def show_chat_history(number: int, is_end: Optional[bool] = True):
        buttons = []
        back_next_buttons = []
        
        if number > 1:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.BACK_PAGE, data=InlineButtonsData.show_chat_history(number - 1))
            )
        
        if not is_end:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.NEXT_PAGE, data=InlineButtonsData.show_chat_history(number + 1)),    
            )
        
        if back_next_buttons:
            buttons.append(back_next_buttons)
        
        # buttons.append(
        #     (
        #         Button.switch_inline(text=InlineButtonString.SHOW_BOX, query=InlineQuery.SHOW_CHAT_HISTORY, same_peer=True),
        #     )
        # )
                            
        return buttons if buttons else None

    @staticmethod
    def show_blocks(number: int, is_end: Optional[bool] = True):
        buttons = []
        back_next_buttons = []
        
        if number > 1:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.BACK_PAGE, data=InlineButtonsData.show_blocks(number - 1))
            )
        
        if not is_end:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.NEXT_PAGE, data=InlineButtonsData.show_blocks(number + 1)),    
            )
        
        if back_next_buttons:
            buttons.append(back_next_buttons)
        
        # buttons.append(
        #     (
        #         Button.switch_inline(text=InlineButtonString.SHOW_BOX, query=InlineQuery.SHOW_BLOCKS, same_peer=True),
        #     )
        # )
                            
        return buttons if buttons else None

    @staticmethod
    def show_anonymouse_message(chat_id: str):
        return (
            (
                Button.inline(text=InlineButtonString.SHOW_ANONYMOUS_MESSAGE, data=InlineButtonsData.show_anonymous_message(chat_id)),
            ),
        )

    @staticmethod
    def reply_to_anonymous_message(chat_id: str):
        return (
            (
                Button.inline(text=InlineButtonString.REPLY_ANONYMOUS_MESSAGE, data=InlineButtonsData.reply_anonymous_message(chat_id)),
            ),
        )

    @staticmethod
    def show_user(user: UserModel, user_self: UserModel, is_chat: Optional[bool] = False):
        
        buttons = []
        
        with SessionLocal() as session:        

            if user.like_status:

                like_q = session.query(LikeModel)

                like_num = like_q.filter_by(liked_user_id=user.user_id).count()
                is_liked = True if like_q.filter_by(liker_user_id=user_self.user_id, liked_user_id=user.user_id).first() else False

                buttons.append(
                    [
                        Button.inline(
                            text=InlineButtonString.like_dislike(like_num=like_num, liked=is_liked), 
                            data=InlineButtonsData.dislike(user.username) if is_liked else InlineButtonsData.like(user.username)
                        ),
                    ]
                )
            
            is_followed = True if session.query(FollowModel).filter_by(follower_user_id=user_self.user_id, followed_user_id=user.user_id).first() else False
            is_blocked = True if session.query(BlockListModel).filter_by(blocker_user_id=user_self.user_id, blocked_user_id=user.user_id).first() else False

            if is_followed:
                follow_text = InlineButtonString.UNFOLLOW
                follow_data = InlineButtonsData.unfollow(user.username)

            else:

                follow_text = InlineButtonString.FOLLOW
                follow_data = InlineButtonsData.follow(user.username)

            if is_blocked:
                block_text = InlineButtonString.UNBLOCK_USER
                block_data = InlineButtonsData.unblock_user(user.username)

            else:
                block_text = InlineButtonString.BLOCK_USER
                block_data = InlineButtonsData.block_user(user.username)
            
            buttons.extend(
                [
                    [
                        Button.inline(text=follow_text, data=follow_data),
                    ],
                    [
                        Button.inline(text=InlineButtonString.SEND_DIRECT_MESSAGE, data=InlineButtonsData.send_direct_message(user.username)),
                        Button.inline(text=InlineButtonString.SEND_CHAT_REQUEST, data=InlineButtonsData.send_chat_request(user.username)),
                    ],
                    [
                        Button.inline(text=InlineButtonString.REPORT_USER, data=InlineButtonsData.report_user(user.username)),
                        Button.inline(text=block_text, data=block_data),
                    ],
                    # [
                    #     Button.inline(text=InlineButtonString.SEND_GIFT, data=InlineButtonsData.send_gift(block_data)),
                    # ],
                ]
            )
            
            if is_chat:

                buttons.append(
                    [
                        Button.inline(text=InlineButtonString.IF_CHAT_ENDED_SEND_NOTIF, data=InlineButtonsData.if_chat_ended_send_notif(user.username)),
                    ]
                )
            
            elif (datetime.now() - user.last_update).seconds > 10:

                buttons.append(
                    [
                        Button.inline(text=InlineButtonString.IF_ONLINED_SEND_NOTIF, data=InlineButtonsData.if_onlined_send_notif(user.username)),
                    ]
                )

        return buttons

    @staticmethod
    def send_chat_request(username: str, time_limit: int):
        return (
            (
                Button.inline(text=InlineButtonString.ACC_CHAT_REQUEST, data=InlineButtonsData.acc_chat_request(username, time_limit)),
                Button.inline(text=InlineButtonString.REJECT_CHAT_REQUEST, data=InlineButtonsData.reject_chat_request(username)),
            ),
        )

    @staticmethod
    def reply_direct_message_to_user(username: str):
        return (
            (
                Button.inline(text=InlineButtonString.REPLY_DIRECT_MESSAGE, data=InlineButtonsData.reply_direct_message(username)),
            ),
        )

    @staticmethod
    def report_user(username: str):
        return (
            (
                Button.inline(text=InlineButtonString.reports_items(ReportsItems.ADVERTISING), data=InlineButtonsData.report_user_item(username, ReportsItems.ADVERTISING)),
            ),
            (
                Button.inline(text=InlineButtonString.reports_items(ReportsItems.MEDIA_18), data=InlineButtonsData.report_user_item(username, ReportsItems.MEDIA_18)),
            ),
            (
                Button.inline(text=InlineButtonString.reports_items(ReportsItems.NUISANCE), data=InlineButtonsData.report_user_item(username, ReportsItems.NUISANCE)),
            ),
            (
                Button.inline(text=InlineButtonString.reports_items(ReportsItems.BROARCAST_INFORMATIONS), data=InlineButtonsData.report_user_item(username, ReportsItems.BROARCAST_INFORMATIONS)),
            ),
            (
                Button.inline(text=InlineButtonString.reports_items(ReportsItems.MEDIA_MESSAGE_18_IN_PROFILE), data=InlineButtonsData.report_user_item(username, ReportsItems.MEDIA_MESSAGE_18_IN_PROFILE)),
            ),
            (
                Button.inline(text=InlineButtonString.reports_items(ReportsItems.WRONG_GENDER), data=InlineButtonsData.report_user_item(username, ReportsItems.WRONG_GENDER)),
            ),
            (
                Button.inline(text=InlineButtonString.reports_items(ReportsItems.OTHERS), data=InlineButtonsData.report_user_item(username, ReportsItems.OTHERS)),
            ),
        )

    @staticmethod
    def select_gender_for_search(search_type: int):
        return (
            (
                Button.inline(text=InlineButtonString.ONLY_BOY, data=InlineButtonsData.search_by(search_type, Genders.MALE, 1)),
                Button.inline(text=InlineButtonString.ONLY_GIRL, data=InlineButtonsData.search_by(search_type, Genders.FEMALE, 1)),
            ),
            (
                Button.inline(text=InlineButtonString.BOTH_GENDERS, data=InlineButtonsData.search_by(search_type, Genders.ALL, 1)),
            ),
        )

    @staticmethod
    def show_user_searched(search_type: int, gender_selected, page: int, is_end):
        buttons = []
        back_next_buttons = []
        
        if page > 1:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.BACK_PAGE, data=InlineButtonsData.search_by(search_type, gender_selected, page - 1)),
            )
        
        if not is_end:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.NEXT_PAGE, data=InlineButtonsData.search_by(search_type, gender_selected, page + 1)),
            )
        
        if back_next_buttons:
            buttons.append(back_next_buttons)
        
        # buttons.append(
        #     (
        #         Button.switch_inline(text=InlineButtonString.SHOW_BOX, query=InlineQuery.SHOW_BLOCKS, same_peer=True),
        #     )
        # )
                            
        return buttons if buttons else None

    @staticmethod
    def select_province_advanced_search(provinces: list[ProvinceModel], selected_provinces: list[str], user_province_id: int):

        buttons = [
            [
                Button.inline(text=InlineButtonString.GET_AGE_RANGE_ADVANCED_SEARCH, data=InlineButtonsData.GET_AGE_RANGE_ADVANCED_SEARCH),
            ],
            [
                Button.inline(text=InlineButtonString.NEAR_USERS, data=InlineButtonsData.select_province_advanced_search(user_province_id)),
                Button.inline(text=InlineButtonString.SELECT_ALL, data=InlineButtonsData.select_province_advanced_search(-1)), # select all provinces :D
            ],
        ]

        provinces_buttons = [
            Button.inline(
                text=f"✅{province.name}" if province.name in selected_provinces else province.name,
                data=InlineButtonsData.select_province_advanced_search(province_id=province.id)
            ) for province in provinces
        ]
        sorted_buttons = [provinces_buttons[i:i+3] for i in range(0, len(provinces_buttons), 3)]
        buttons.extend(sorted_buttons)
        return buttons

    @staticmethod
    def select_ages_advanced_search():
        
        buttons = [Button.inline(text=str(i), data=InlineButtonsData.select_age_advanced_search(i)) for i in range(AGE_MIN, AGE_MAX)]
        sorted_buttons = [buttons[i:i+7] for i in range(0, len(buttons), 7)]
        return sorted_buttons
    
    @staticmethod
    def order_by_advanced_search(search_message_id: int):
        return (
            (
                Button.inline(text=InlineButtonString.ORDER_BY_NEAR_USERS, data=InlineButtonsData.advanced_search_pages(search_message_id, AdvancedSearchOrderBy.NEAR_USERS, 1)),
                Button.inline(text=InlineButtonString.ORDER_BY_LAST_SEEN_RECENTLY, data=InlineButtonsData.advanced_search_pages(search_message_id, AdvancedSearchOrderBy.LAST_SEEN_RECENTLY, 1)),
            ),
            (
                Button.inline(text=InlineButtonString.ORDER_BY_MAX_AGE, data=InlineButtonsData.advanced_search_pages(search_message_id, AdvancedSearchOrderBy.MAX_AGE, 1)),
                Button.inline(text=InlineButtonString.ORDER_BY_MIN_AGE, data=InlineButtonsData.advanced_search_pages(search_message_id, AdvancedSearchOrderBy.MIN_AGE, 1)),
            ),
            (
                Button.inline(text=InlineButtonString.ORDER_BY_ONLY_ONLINE_NO_BUSY, data=InlineButtonsData.advanced_search_pages(search_message_id, AdvancedSearchOrderBy.ONLY_ONLINE_NO_BUSY, 1)),
            ),
        )

    @staticmethod
    def advanced_search(page: int, is_end: Optional[bool] = False):
        buttons = []
        back_next_buttons = []
        
        if page > 1:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.BACK_PAGE, data=InlineButtonsData.show_followings(page - 1))
            )
        
        if not is_end:
            back_next_buttons.append(
                Button.inline(text=InlineButtonString.NEXT_PAGE, data=InlineButtonsData.show_followings(page + 1)),    
            )
        
        if back_next_buttons:
            buttons.append(back_next_buttons)
        
        # buttons.append(
        #     (
        #         Button.switch_inline(text=InlineButtonString.SHOW_BOX, query=InlineQuery.SHOW_FOLLOWINGS, same_peer=True),
        #     )
        # )
                            
        return buttons if buttons else None

    @staticmethod
    def end_chat(chat_id: str):
        return (
            (
                Button.inline(text=InlineButtonString.CANCEL_END_CHAT, data=InlineButtonsData.CANCEL_END_CHAT),
                Button.inline(text=InlineButtonString.ACC_END_CHAT, data=InlineButtonsData.acc_end_chat(chat_id)),
            ),
        )

    @staticmethod
    def user_reported(user_id: int):
        return (
            (
                Button.inline(text=InlineButtonString.SHOW_USER_INFO, data=InlineButtonsData.show_user_profile(user_id)),
            ),
            (
                Button.inline(text=InlineButtonString.BAN_USER, data=InlineButtonsData.acc_report(user_id)),
                Button.inline(text=InlineButtonString.REJECT, data=InlineButtonsData.REJECT_REPORT),
            )
        )

    @staticmethod
    def show_buy_coin_with_stars_plans():
        return [
            [
                Button.inline(
                    text=InlineButtonString.buy_coin_with_stars(COIN_PLANS[plan][0], COIN_PLANS[plan][1]), 
                    data=InlineButtonsData.buy_coin_with_starts(plan)
                )
            ]
            for plan in COIN_PLANS.keys()
        ]


    ADMIN_PANEL = (
        (
            Button.inline(text=InlineButtonString.BOT_STATS, data=InlineButtonsData.BOT_STATS),
        ),
        (
            Button.inline(text=InlineButtonString.ADMIN_SETTING_PANEL, data=InlineButtonsData.ADMIN_SETTING_PANEL),
            Button.inline(text=InlineButtonString.USER_SETTING_PANEL, data=InlineButtonsData.USER_SETTING_PANEL)
        ),
        (
            Button.inline(text=InlineButtonString.SEND_PANEL, data=InlineButtonsData.SEND_PANEL),
            Button.inline(text=InlineButtonString.CHANNEL_PANEL, data=InlineButtonsData.CHANNEL_PANEL)
        ),
        (
            Button.inline(text=InlineButtonString.CHANGE_CONFIGS, data=InlineButtonsData.CHANGE_CONFIGS),
        ),
    )

    ADMIN_SETTING = (
        (
            Button.inline(text=InlineButtonString.ADD_ADMIN, data=InlineButtonsData.ADD_ADMIN),
            Button.inline(text=InlineButtonString.DELETE_ADMIN, data=InlineButtonsData.DELETE_ADMIN)
        ),
        (
            Button.inline(text=InlineButtonString.SHOW_ADMINS, data=InlineButtonsData.SHOW_ADMINS),
        ),
        (
            back_to(back_to=BackToEnum.ADMIN_PANEL),
        )
    )

    USER_SETTING = (
        (
            Button.inline(text=InlineButtonString.BAN_USER, data=InlineButtonsData.BAN_USER),
            Button.inline(text=InlineButtonString.UNBAN_USER, data=InlineButtonsData.UNBAN_USER),
        ),
        (
            Button.inline(text=InlineButtonString.SHOW_USER_INFO, data=InlineButtonsData.SHOW_USER_INFO),
        ),
        (
            back_to(back_to=BackToEnum.ADMIN_PANEL),
        )
    )

    SEND_PANEL = (
        (
            Button.inline(text=InlineButtonString.SEND_TO_USER, data=InlineButtonsData.SEND_TO_USER),
            Button.inline(text=InlineButtonString.SEND_TO_USERS, data=InlineButtonsData.SEND_TO_USERS)
        ),
        (
            back_to(back_to=BackToEnum.ADMIN_PANEL),
        )
    )

    CONFIGS_PANEL = (
        (
            Button.inline(text=InlineButtonString.CHANGE_RULES_TEXT, data=InlineButtonsData.CHANGE_RULES_TEXT),
        ),
        (
            Button.inline(text=InlineButtonString.CHANGE_HELP_TEXT, data=InlineButtonsData.CHANGE_HELP_TEXT),
        ),
        (
            Button.inline(text=InlineButtonString.CHANGE_ENTERY_PRIZE, data=InlineButtonsData.CHANGE_ENTERY_PRIZE),
        ),
        (
            Button.inline(text=InlineButtonString.CHANGE_REFERRAL_BONUS, data=InlineButtonsData.CHANGE_REFERRAL_BONUS),
        ),
        (
            Button.inline(text=InlineButtonString.CHANGE_SUPPORT_CHANNEL, data=InlineButtonsData.CHANGE_SUPPORT_CHANNEL),
        ),
        (
            back_to(back_to=BackToEnum.ADMIN_PANEL),
        )
    )

    CANCEL_ADMIN = (
        Button.inline(text=InlineButtonString.BACK, data=InlineButtonsData.CANCEL_ADMIN),
    )
    
    CANCEL_USER = (
        Button.inline(text=InlineButtonString.BACK, data=InlineButtonsData.CANCEL_USER),
    )

    USERS_SEARCH = (
        (
            Button.inline(text=InlineButtonString.PEERS, data=InlineButtonsData.select_search_by(SearchBy.AGE)),
            Button.inline(text=InlineButtonString.FELLOW_PROVINCE, data=InlineButtonsData.select_search_by(SearchBy.PROVINCE)),
        ),
        (
            Button.inline(text=InlineButtonString.ADVANCED_SEARCH, data=InlineButtonsData.ADVANCED_SEARCH),
        ),
        (
            Button.inline(text=InlineButtonString.NEW_USERS, data=InlineButtonsData.select_search_by(SearchBy.NEW_USERS)),
            Button.inline(text=InlineButtonString.NOT_BUSY, data=InlineButtonsData.select_search_by(SearchBy.NO_BUSY)),
        ),
        (
            Button.inline(text=InlineButtonString.NEAR_USERS, data=InlineButtonsData.select_search_by(SearchBy.NEAR_USERS)),
        ),
    )
        
    COMPLETE_PROFILE = (
        (
            Button.inline(text=InlineButtonString.COMPLETE_PROFILE, data=InlineButtonsData.COMPLETE_PROFILE),
        ),
    )

    SILENT_PLANS = (
        (
            Button.inline(text=InlineButtonString.SILENT_FOR_30_MIN, data=InlineButtonsData.silent_for_min(30)),
            Button.inline(text=InlineButtonString.SILENT_FOR_60_MIN, data=InlineButtonsData.silent_for_min(60)),
        ),
        (
            Button.inline(text=InlineButtonString.SILENT_FOR_1_DAY, data=InlineButtonsData.silent_for_min(1440)),
        ),
    )
    
    SELECT_SHOW_FRIENDS_TYPE = (
        (
            Button.inline(text=InlineButtonString.FOLLOWERS, data=InlineButtonsData.show_followers(1)),
            Button.inline(text=InlineButtonString.FOLLOWINGS, data=InlineButtonsData.show_followings(1)),
        ),
    )

    SELECT_FOR_EDIT = (
        (
            Button.inline(text=InlineButtonString.CHANGE_PROFILE_IMAGE, data=InlineButtonsData.CHANGE_PROFILE_IMAGE),
            Button.inline(text=InlineButtonString.CHANGE_NAME, data=InlineButtonsData.CHANGE_NAME),
        ),
        (
            Button.inline(text=InlineButtonString.CHANGE_AGE, data=InlineButtonsData.CHANGE_AGE),
            Button.inline(text=InlineButtonString.CHANGE_CITY, data=InlineButtonsData.CHANGE_CITY),
        ),
        (
            Button.inline(text=InlineButtonString.CHANGE_GENDER, data=InlineButtonsData.CHANGE_GENDER),
        ),
    )

    GET_GPS = (
        (
            Button.inline(text=InlineButtonString.GET_GPS, data=InlineButtonsData.GET_GPS),
        ),
    )

    DELETE_ACCOUNT = (
        (
            Button.inline(text=InlineButtonString.ACC, data=InlineButtonsData.ACC_DELETE_ACCOUNT),
            Button.inline(text=InlineButtonString.REJECT, data=InlineButtonsData.REJECT_DELETE_ACCOUNT),  
        ),
    )

    CANCEL_SILENT = (
        (
            Button.inline(text=InlineButtonString.CANCEL_SILENT, data=InlineButtonsData.CANCEL_SILENT),
        ),
    )

    SELECT_GENDER_ADVANCED_SEARCH = (
        (
            Button.inline(text=InlineButtonString.ONLY_BOY, data=InlineButtonsData.select_gender_advanced_search(Genders.MALE)),
            Button.inline(text=InlineButtonString.ONLY_GIRL, data=InlineButtonsData.select_gender_advanced_search(Genders.FEMALE)),
        ),
        (
            Button.inline(text=InlineButtonString.BOTH_GENDERS, data=InlineButtonsData.select_gender_advanced_search(Genders.ALL)),
        ),
    )

    SELECT_LAST_SEEN_RECENTLY_ADVANCED_SEARCH = (
        (
            Button.inline(text=InlineButtonString.LAST_SEEN_1_HOURS_AGO, data=InlineButtonsData.select_last_seen_advanced_search(AdvancedSearchLastSeenRecentlyItem.LAST_SEEN_1_HOURS_AGO)),
            Button.inline(text=InlineButtonString.LAST_SEEN_6_HOURS_AGO, data=InlineButtonsData.select_last_seen_advanced_search(AdvancedSearchLastSeenRecentlyItem.LAST_SEEN_6_HOURS_AGO)),
        ),
        (
            Button.inline(text=InlineButtonString.LAST_SEEN_1_DAY_AGO, data=InlineButtonsData.select_last_seen_advanced_search(AdvancedSearchLastSeenRecentlyItem.LAST_SEEN_1_DAY_AGO)),
            Button.inline(text=InlineButtonString.LAST_SEEN_3_DAY_AGO, data=InlineButtonsData.select_last_seen_advanced_search(AdvancedSearchLastSeenRecentlyItem.LAST_SEEN_3_DAY_AGO)),
        ),
        (
            Button.inline(text=InlineButtonString.LAST_SEEN_7_DAY_AGO, data=InlineButtonsData.select_last_seen_advanced_search(AdvancedSearchLastSeenRecentlyItem.LAST_SEEN_7_DAY_AGO)),
            Button.inline(text=InlineButtonString.LAST_SEEN_ALL, data=InlineButtonsData.select_last_seen_advanced_search(AdvancedSearchLastSeenRecentlyItem.LAST_SEEN_ALL)),
        ),
    )

    CANCEL_SEARCHIN = (
        (
            Button.inline(text=InlineButtonString.CANCEL_SEARCH, data=InlineButtonsData.CANCEL_SEARCH),
        ),
    )

# endregion
