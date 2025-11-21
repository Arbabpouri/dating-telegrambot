import re
from enum import StrEnum, unique
from datetime import datetime, timedelta
from jdatetime import datetime as jdatetime
from typing import Iterable, Optional, List
from pydantic import BaseModel, field_validator

from models.channel_model import ChannelModel
from models.config_model import ConfigsModel
from models.user_model import UserModel, Genders
from settings.config import (
    SUPPORT_USERNAME, 
    BOT_NAME,
    NAME_LEN_CHAR, 
    USERNAME_LIMIT_MIN, 
    USERNAME_LIMIT_MAX, 
    SEND_GPS_HELP_URL,
    PROFILE_COMPLETE_BONUS,
    ACC_CHAT_REQUSET_TIME_LIMIT,
    DIRECT_CHAR_MAX,
)
from settings.client import BOT_USERNAME
from buttons.commands import Commands
from buttons.inline_buttons import InlineButtonString
from buttons.text_buttons import TextButtonsString
from functions.step_functions import get_user_step, Parts
from functions.gps_functions import get_distance

# region functions


@unique
class ShowUserTypes(StrEnum):
    FOLLOWERS = "🔻 لیست کاربرانی که فالوت کردن\n\n"
    FOLLOWINGS = "🔻 لیست کاربرانی که فالو کردی\n\n"
    LIKERS = "🔻 لیست کاربرانی که لایکت ❤️ کرده اند\n\n"
    BLOCKED = "🔻 لیست کاربرانی که بلاک کردی\n\n"
    CHAT_HISTORY = "📋 لیست کسانی که اخیرا باهاشون چت کردی ❕\n\n"
    LAST_SEEN_RECENTLY = "👫 کاربرانی که به تازگی از ربات بازدید کردند\n\n"
    ADVANCED_SEARCH = "🎌 لیست افراد جست و جو شده"


@unique
class GendersStrings(StrEnum):
    MALE = "پسر 🧔‍♂️"
    FEMALE = "دختر 👩"
    ALL = "همه"


class AdvancedSearchExtraxtInfo(BaseModel):
    gender: str = GendersStrings.ALL
    selected_provinces: List[str] = []
    age_range: List[Optional[int]] = [None, None]
    last_seen: Optional[str] = None

    @field_validator("age_range")
    def fix_age_range_order(cls, v):
        if v[0] is not None and v[1] is not None and v[1] < v[0]:
            return [v[1], v[0]]
        return v


def silent_to(datetime: datetime) -> str:
    time = jdatetime.fromgregorian(datetime=datetime).strftime('%Y/%m/%d %H:%M:%S')
    return f"🔕 شما تا <code>{time}</code> بیصدا شدید"

def bot_stats(
    users: int,
    boys: int,
    girls: int,
    users_today: int,
    channels: int,
    no_gender: int,
    success_chats: int,
    anoneymous_chats: int,
    invited_users: int,
    completed_profiles: int
) -> str:
    return (
        "📊 <b>آمار ربات</b>\n"
        "<b>━━━━━━━━━━━━━━━━━━━</b>\n"
        f"🫂 <b>کل کاربران:</b> {users}\n"
        f"🧔‍♂️ <b>پسرها:</b> {boys}\n"
        f"👩 <b>دخترها:</b> {girls}\n"
        f"❓ <b>بدون انتخاب جنسیت:</b> {no_gender}\n"
        "<b>━━━━━━━━━━━━━━━━━━━</b>\n"
        f"👤 <b>کاربران ۲۴ ساعت اخیر:</b> {users_today}\n"
        f"💬 <b>گفتگوهای ناشناس موفق:</b> {success_chats}\n"
        f"🔐💬<b>تعداد پیام های ناشناس:</b> {anoneymous_chats}\n"
        f"🤝 <b>کاربران دعوت‌شده:</b> {invited_users}\n"
        f"📇 <b>پروفایل کامل‌شده:</b> {completed_profiles}\n"
        "<b>━━━━━━━━━━━━━━━━━━━</b>\n"
        f"🔐 <b>کانال‌های قفل‌شده:</b> {channels}\n"
    )


def my_account(user: UserModel) -> str:
    return (

        f"•نام: <a href='https://t.me/{BOT_USERNAME}'>{user.name}</a>\n"
        f"•جنسیت: {GendersStrings.MALE if user.gender == Genders.MALE else GendersStrings.FEMALE}\n"
        f"دنبال کننده ها: {len(user.followers)}\n"
        f"دنبال میکند: {len(user.followings)}\n"
        f"•استان: {user.province.name}\n"
        f"•شهر: {user.city.name}\n"
        f"•سن: {user.age}\n"
        f"🆔 : /user_{user.username}\n"
        f"تعداد لایک ها : {len(user.likes)}\n\n"

        f"تنظیم حالت سایلنت : {Commands.SILENT}"
    )

def referral_banner(referral_code: int, referral_info: ConfigsModel) -> str:
    return (
        "😴 حوصلت سر رفته؟\n"
        "🤔 دلت یه هم‌صحبت می‌خواد؟\n\n"

        "💌 یه دوستی‌نو فقط با یه “سلام” شروع میشه!\n\n"

        "📲 همین الان بیا توی <b>ربات چت و دوستیابی دوستینو</b>\n"
        "🔥 ناشناس چت کن، دوست جدید پیدا کن، هم‌صحبت شو و لحظه‌هات رو شیرین کن!\n\n"

        f"🎁 به کاربرای جدید هم {referral_info.entry_prize:,} سکه هدیه خوش آمدگویی میده از دستش نده 🥳👇\n\n"

        "❤️ تو هم یکی از ما شو!\n"
        "👇 همین الان وارد شو 👇\n"
        f"👉 https://t.me/{BOT_USERNAME}/?start={referral_code}"

    )

def referral_reply(user: UserModel, referral_info: ConfigsModel) -> str:
    return (
        f"⚠️ بنر بالا را برای دوستانتان ارسال کنید و به ازای هر شخصی که با لینک شما در ربات عضو شود {referral_info.referral_bonus:,} سکه اعتبار هدیه دریافت خواهید کرد.\n\n"

        f"👥 تعداد زیرمجموعه شما: {len(user.user_referrals)}"
    )

def show_admins(admins: Iterable[UserModel]) -> str:
    message = "👥 ادمین ها : \n\n"
    for index, admin in enumerate(admins):
        message += f"👤 <b>{index}</b> - <code>{admin.user_id}</code> \n"

    return message

def message_sended(success_num: int) -> str:
    return f"👥 پیام شما با موفقیت برای {success_num} نفر ارسال شد"

def channel_deleted(channel: ChannelModel) -> str:
    return (
        "📌 کانال به مشخصات زیر به خاطر حذف ربات از ادمین ها دیلیت شد\n\n"
        f"🔸 id : {channel.channel_id}\n"
        f"🔸 title : {channel.channel_name}\n"
        f"🔸 url : {channel.channel_url}\n"
    )

def referral_bonus(invited_user_id: int, amount: int) -> str:
    return (
        f"💰 کاربر عزیز شما زیر مجموعه جدید گرفتید به ایدی <code>{invited_user_id}</code> سکه و مقدار {amount:,} به شما داده شد"
    )

def user_informations(user: UserModel) -> str:
    return (

        f"•نام: <a href='https://t.me/{BOT_USERNAME}'>{user.name}</a>\n"
        f"•جنسیت: {GendersStrings.MALE if user.gender == Genders.MALE else GendersStrings.FEMALE}\n"
        f"دنبال کننده ها: {len(user.followers)}\n"
        f"دنبال میکند: {len(user.followings)}\n"
        f"•استان: {user.province.name}\n"
        f"•شهر: {user.city.name}\n"
        f"•سن: {user.age}\n"
        f"🆔 : /user_{user.username}\n"
        f"تعداد لایک ها : {len(user.likes)}"

    )

def find_user(text: str | None = None) -> str:
    return f"چه کسایی رو از لیست {text} نشونت بدم؟\nانتخاب کن👇" if text else "کیو پیدا کنم برات؟ انتخاب کن 👇"

def first_message_to_user(referral_bonus: int) -> str:
    return (
f"""
🔻《{BOT_NAME}》 چیه🤔؟
یه ربات چت #ناشناس که میتونی باهاش با افراد مختلف حرف بزنی و وقت بگذرونی.

🔻چجوری #رایگان از ربات استفاده کنم؟
با 《{InlineButtonString.CHANCE_SEARCH}》 بصورت نامحدود و  بدون نیاز به سکه چت کن !

🔻چجوری دوستامو دعوت کنم و #سکه بدست بیارم؟
کافیه /link رو بزنی و لینک مخصوص خودتو دریافت کنی ، با معرفی هرکودوم از دوستات {referral_bonus} تا سکه بگیری 😍

🔻 سوالامو از کجا بپرسم؟
آیدی تیم #پشتیبانی ربات @{SUPPORT_USERNAME} هست که هروقت به مشکلی برخوردی یا انتقاد و پیشنهادی داشتی میتونی با ما درمیون بزاری.

🔻 اطلاعاتمو چجوری ویرایش کنم؟
همونطور که میدونی تو این ربات یه #پروفایل داری ! برای ویرایش کردن اطلاعاتت گزینه 《{InlineButtonString.MY_ACCOUNT}》  رو از منو انتخاب کن بعد《{InlineButtonString.EDIT_ACCOUNT}》 رو بزن.🙌
"""
    )

def get_gender(name: str) -> str:
    return (
f"""
سلام {name} عزیز ✋

به 《{BOT_NAME}》 خوش اومدی ، توی این ربات می تونی افراد #نزدیک ات رو پیدا کنی و باهاشون آشنا شی و یا به یه نفر بصورت #ناشناس وصل شی و باهاش #چت کنی ❗️

- استفاده از این ربات رایگانه و اطلاعات تلگرام شما مثل اسم،عکس پروفایل یا موقعیت GPS کاملا محرمانه هست😎

برای شروع بهم بگو دختری یا پسر ؟ 👇
"""
    )
    
def gender_geted(is_boy: bool) -> str:
    gender = "🙋🏻‍♂️ پسر" if is_boy else "🙋🏻‍♀️ دختر"
    return f"خب {gender} عزیز، واسه ادامه ثبت نام به اطلاعات بیشتری ازت نیاز دارم که بتونم برات افراد رو پیدا کنم تا باهاشون صحبت کنی."

def anonymous_url(user_name: str, anonymous_code: str) -> str:
    return (
        f"سلام {user_name} هستم ✋\n\n"

        "لینک زیر رو لمس کن و هر حرفی که تو دلت هست یا هر انتقادی که نسبت به من داری رو با خیال راحت بنویس و بفرست. بدون اینکه از اسمت باخبر بشم پیامت به من می‌رسه. خودتم می‌تونی امتحان کنی و از بقیه بخوای راحت و ناشناس بهت پیام بفرستن، حرفای خیلی جالبی می‌شنوی! 😉\n\n"

        "👇👇\n"
        f"https://t.me/{BOT_USERNAME}?start={anonymous_code}"
    )

def anonymous_url_instagram(anonymous_code: str) -> str:
    return (
        "میخوای دنبال کننده های اینستاگرامت برات پیام ناشناش بفرستن؟ 🤔\n\n"

        "کافیه لینک ناشناس رو کپی کنی و توی قسمت گفته شده در پروفایلت وارد کنی(☝️)\n\n"

        "لینک مخصوصت 👇\n"
        f"https://t.me/{BOT_USERNAME}?start={anonymous_code}"
    )

def complete_profile(profile: bool, gps: bool) -> str:
    not_complete = ""
    
    if profile: not_complete += "عکس , "
    if gps: not_complete += "موقعیت جی پی اس , "
    
    return (    
        f"🔔 فقط {int(profile) + int(gps)} قدم تا تکمیل پروفایل !\n\n"

        f"اطلاعات تکمیل نشده ی شما : {not_complete}\n\n"

        f"پروفایل خود را تکمیل کنید👇 و {PROFILE_COMPLETE_BONUS} سکه دریافت کنید .\n\n"
    )    

async def show_users(user_self: UserModel, users: Iterable[UserModel], show_users_type: str) -> str:
    
    text = show_users_type
    gps_user_self = (user_self.gps_x, user_self.gps_y) if (user_self.gps_x and user_self.gps_y) else (user_self.city.gps_x, user_self.city.gps_y)

    for user in users:
        try:

            distance = 0
            gps_user = (user.gps_x, user.gps_y) if (user.gps_x and user.gps_y) else (user.city.gps_x, user.city.gps_y)
            distance = get_distance(gps_user_self, gps_user)
            distance = round(distance, 2)

            time_type = (datetime.now() - user.last_update)
            time_text = None
            time_str = None

            user_step = await get_user_step(user.user_id)

            if user_step and user_step.step == Parts.CHAT:
                time_str = "هم اکنون 👀 آنلایـــن <code>(💬 درحال چت...)</code>"
            
            elif time_type.seconds <= 10:
                time_str = f"👀 هم اکنون آنلاین است"
            else:

                if time_type.days:
                    
                    time_text = f"{time_type.days} روز"

                elif time_type.seconds >= 60:

                    minute = time_type.seconds // 60

                    if minute >= 60:
                
                        time_text = f"{minute // 60} ساعت"
                    
                    else:
                
                        time_text = f"{minute} دقیقه"
            
                else:

                    time_text = f"{time_type.seconds} ثانیه"
                
                time_str = f"⏱️ {time_text} پیش آنلاین بوده"

            text += (
                f"{'👨‍🦰' if user.gender == Genders.MALE else '👱‍♀️'} نام‌: <a href='{BOT_USERNAME}'><b>{user.name}</b></a> (سن: <b>{user.age})</b>\n"
                f"استان: <b>{user.province.name} ({user.city.name})</b> (📍 <code>{distance} km</code>)\n"
                f"<code><i>{time_str}</i></code>\n"
                f"🆔 : {Commands.USER}_{user.username}\n"
                "〰️〰️〰️〰️〰️〰️〰️〰️〰️〰️\n"
            )
        except Exception as e:
            continue

    return text

def buy_balance(balance: int) -> str:
    return (
        f"💰 شما {balance} سکه در حساب خود دارید 😃.\n"
        "ــــــــــــــــــــــــــــــــــــــــ\n"
        "راه های زیادی جهت دریافت سکه بیشتر وجود داره. میتونی از لیست زیر، یکی رو انتخاب کنی! 😇\n\n"

        "1️⃣ معرفی دوستان (رایگان) :\n"
        f"برای افزایش سکه به صورت رایگان بنر لینک⚡️ مخصوص خودت ({Commands.REFERRAL}) رو برای دوستات  بفرست و 20 سکه دریافت کن"
    )

def send_anonymous_message(user_name: str) -> str:
    return(
        f"در حال ارسال پیام ناشناس به {user_name} هستی\n\n"

        "می‌تونی هر حرف یا انتقادی که تو دلت هست رو بگی چون پیامت به صورت کاملا ناشناس ارسال می‌شه!\n"
        "👇👇👇👇"
    )

def show_user(user: UserModel, user_self: UserModel, is_chating: Optional[bool] = False) -> str:
    
    distance = 0

    gps_user_self = (user_self.gps_x, user_self.gps_y) if (user_self.gps_x and user_self.gps_y) else (user_self.city.gps_x, user_self.city.gps_y)
    gps_user = (user.gps_x, user.gps_y) if (user.gps_x and user.gps_y) else (user.city.gps_x, user.city.gps_y)

    distance = get_distance(gps_user_self, gps_user)
    distance = round(distance, 2)

    time_type = (datetime.now() - user.last_update)
    
    time_text = None
    time_str = None

    if is_chating:
        time_str = "هم اکنون 👀 آنلایـــن <code>(💬 درحال چت...)</code>"
    
    elif time_type.seconds <= 10:
        time_str = f"👀 هم اکنون آنلاین است"
    else:

        if time_type.days:
            
            time_text = f"{time_type.days} روز"

        elif time_type.seconds >= 60:

            minute = time_type.seconds // 60

            if minute >= 60:
        
                time_text = f"{minute // 60} ساعت"
            
            else:
        
                time_text = f"{minute} دقیقه"
       
        else:

            time_text = f"{time_type.seconds} ثانیه"
        
        time_str = f"⏱️ {time_text} پیش آنلاین بوده"

    return (
        f"• نام: {user.name}\n"
        f"• جنسیت: {'👨‍🦰 پسر' if user.gender == Genders.MALE else '👩 دختر'}\n"
        f"• استان: {user.province.name}\n"
        f"• شهر: {user.city.name}\n"
        f"• سن: {user.age}\n"

        f"{time_str}\n\n"

        f"🆔 : /user_{user.username}\n"
        f"فاصله : {distance} کیلومتر"
    )

def you_liked(liker: UserModel) -> str:
    return f"شما توسط {liker.name} لایک ❤️ شدید"

def you_followed(follower: UserModel) -> str:
    return f"شما توسط {follower.name} فالو 👤 شدید"

def chat_request_sended(to_user: UserModel) -> str:
    return (
        f"💬 درخواست چت شما برای {to_user.name} ارسال شد"
    )

def you_have_chat_request(from_user: UserModel) -> str:
    return (
        f"({from_user.name}) {Commands.USER}_{from_user.username}\n"
        "بهت یه درخواست چت فرستاده, میتونی قبول کنی یا ردش کنی 😉\n\n"

        f"یادت باشه این درخواست تا {ACC_CHAT_REQUSET_TIME_LIMIT} دقیقه معتبره !\n"
        f"{jdatetime.fromgregorian(datetime=datetime.now() + timedelta(minutes=ACC_CHAT_REQUSET_TIME_LIMIT)).strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        f"💡با فعال کردن حالت سکوت ، کسی امکان درخواست چت به شما را نخواهد داشت 👈 {Commands.SILENT}"
    )

def send_direct_message(to_user: UserModel) -> str:
    return f"شما در حال ارسال دایرکت به کاربر {to_user.name} هستید, لطفا پیام خود را ارسال کنید (فقط متن)"

def report_user(user: UserModel) -> str:

    return (
        "⚠️ فرم ارسال گزارش عدم رعایت قوانین\n\n"

        f"چرا میخوای ({user.name}) {Commands.USER}_{user.username} رو گزارش کنی؟\n\n"

        "- توجه : تمامی گزارشات بررسی خواهند شد و 🔴 ارسال گزارشات اشتباه موجب مسدود شدن شما خواهد شد.\n\n"

        "انتخاب کن 👇\n\n"
    )

def you_accept_chat_request(sender_user: UserModel) -> str:
    return (
        f"شما درخواست چت کاربر {sender_user.name} را قبول کردید, هم اکنون میتوانید با او چت کنید"
    )

def you_rejected_chat_request(sender_user: UserModel) -> str:
    return (
        f"شما درخواست چت کاربر {sender_user.name} را رد کردید"
    )

def your_chat_request_accepted(by_user: UserModel) -> str:
    return (
        f"درخواست چت شما به کاربر {by_user.name} توسط ایشان قبول شد. هم اکنون میتوانید با وی چت کنید"
    )

def your_chat_request_rejected(by_user: UserModel) -> str:
    return (
        f"درخواست چت شما به کاربر {by_user.name} توسط ایشان رد شد"
    )

def you_have_direct_message(from_user: UserModel, message: str) -> str:
    return (
        f"🆕 شما یک پیام دایرکت از طرف ({from_user.name}) {Commands.USER}_{from_user.username} دارید\n\n"

        f"📨 پیام : {message}"
    )

def direct_message_sended(to_user: UserModel) -> str:
    return (
        f"📩 پیام شما برای کاربر {to_user.name} ارسال شد"
    )

def send_report_to_admin(reporter_user: UserModel, reported_user: UserModel, report_type: str) -> str:

    return (
        "🆕 <b> - گزارش ریپورت جدید </b>\n\n"

        f"⛔️ کاربر : \n"
        f"<code>{Commands.USER}_{reporter_user.username}</code>\n"
        f"⛔️ با شناسه کاربری : <code>{reporter_user.user_id}</code>\n\n"

        f"📸  توسط کاربر : \n"
        f"<code>{Commands.USER}_{reported_user.username}</code>\n"
        f"📸 با شناسه کاربری : <code>{reported_user.user_id}</code>\n\n"

        f"📚 به دلیل : <b>{report_type}</b>\n\n"
        
        "✅ گزارش شد"
    )

def user_reported(user: UserModel) -> str:
    return f"کاربر ({user.name}) {Commands.USER}_{user.username} توسط شما گزارش شد ✅"

def advanced_search_string(
        gender: str, 
        provinces: Optional[list] = [], 
        ages: Optional[list[int, int]] = [None, None], 
        last_seen: Optional[str] = 'بدون انتخاب',
        extra_text: Optional[str] = None
    ) -> str:


    text = (
        f"👫 جنسیت : [{gender}]\n\n"

        f"🎌 استان های انتخاب شده  : [{', '.join(provinces)}]\n\n"

        f"👥 بازه سنی : [{ages[0] if isinstance(ages[0], int) else '❓'} - {ages[1] if isinstance(ages[1], int) else '❓'}]\n\n"

        f"👀 آخرین حضور : [{last_seen if last_seen else 'بدون انتخاب'}]"
    )

    if extra_text:
        text += f"\n\n{extra_text}"

    return text

def advanced_search_extract_info(text: str) -> AdvancedSearchExtraxtInfo:

    keys_to_extract = {
        "جنسیت": "gender",
        "استان های انتخاب شده": "selected_provinces",
        "بازه سنی": "age_range",
        "آخرین حضور": "last_seen"
    }

    pattern = r'(.*?)\s*:\s*\[([^\]]*?)\]'
    matches = re.findall(pattern, text)

    extracted = {}

    for k, v in matches:
        k_clean = k.strip()
        for fa_key in keys_to_extract:
            if fa_key in k_clean:
                extracted[keys_to_extract[fa_key]] = v.strip()
                break

    gender = extracted.get("gender", GendersStrings.ALL)

    provinces = extracted.get("selected_provinces", "")
    selected_provinces = [p.strip() for p in provinces.split(',') if p.strip()] if provinces else []

    age_range = [None, None]
    if "age_range" in extracted:
        parts = extracted["age_range"].strip().split("-")
        if len(parts) == 2:
            left = parts[0].strip()
            right = parts[1].strip()
            a = int(left) if left.isdigit() else None
            b = int(right) if right.isdigit() else None
            age_range = [a, b]
        elif len(parts) == 1:
            value = parts[0].strip()
            if value.isdigit():
                age_range = [int(value), int(value)]

    last_seen = extracted.get("last_seen")
    last_seen = last_seen if last_seen else 'بدون انتخاب'

    return AdvancedSearchExtraxtInfo(
        gender=gender,
        selected_provinces=selected_provinces,
        age_range=age_range,
        last_seen=last_seen
    )

def province_selected_or_no(province_name: str, is_selected: Optional[bool] = True) -> str:
    text = f"استان {province_name} "
    text += "انتخاب شد ✅" if is_selected else "حذف شد ❌"
    return text

def get_age(is_min: Optional[bool] = True) -> str:
    return f"{'حداقل' if is_min else 'حداکثر'} سن بازه رو انتخاب کن 👇"

def user_onlined_notif(username: str) -> str:
    return f"⚡️ کاربر {Commands.USER}_{username} انلاین شد."

def chat_finished_notif(username: str) -> str:
    return f"💬 چت کاربر {Commands.USER}_{username} به اتمام رسید و اکنون در دسترس است."

def searching_user(search_of: str) -> str:
    return (
        "🔎 درحال جستجوی مخاطب ناشناس شما\n"
        f"{search_of}\n\n"

        "⏳ حداکثر تا ۲ دقیقه صبر کنید."
    )

def chat_started(user: UserModel) -> str:
    return (
        f"چت شما با کاربر ({user.name}) {Commands.USER}_{user.username} شروع شد بهش سلام کن :)\n\n"

        "🤖 پیام سیستم 👇🏻\n\n"

        "⚠️ اخطار : به هیچ کاربری در ربات اعتماد نکنید و اطلاعات شخصیتان را در اختیار کسی قرار ندهید!"
    )

def quest_for_end_chat(with_user: UserModel) -> str:
    return f"مطمئنی که میخوای گفتگو رو با ({with_user.name}) {Commands.USER}_{with_user.username} تموم کنی ⁉️"
    
def end_chat(with_user: UserModel, closed_by_me: bool = True) -> str:
    return (
        f"چت با ({with_user.name}) {Commands.USER}_{with_user.username} از طرف {'خودت' if closed_by_me else 'ایشان'} بسته شد.\n\n"

        f"برای گزارش عدم رعایت قوانین ({Commands.RULES}) می توانید با لمس 《 {InlineButtonString.REPORT_USER} 》 در پروفایل، کاربر را گزارش کنید."
    )

def delete_chat_history(chat_id: str) -> str:

    return (
        "با کلیک روی دستور زیر, شما میتوانید پیان های خود را از پیوی کاربر پاک کنید\n\n"

        f"{Commands.DELETE_CHAT_HISTORY}_{chat_id}\n\n"

        "این دستور فقط تا 30 دقیقه دیگر قابل استفاده است"
    )

def successfully_payment(amount: int) -> str:
    return f"سکه های حساب شما {amount:,} تا بیشتر شد, مرسی از پرداختت عزیزم :)"


# endregion

# region variable

START_MENU = "🔹 سلام به ربات خوش اومدی, از منوی زیر انتخاب کن :"
ADMIN_PANEL = "💢 به پنل ادمین خوش آمدید"
CONTACT_US = "💬 تنها جهت پیگیری برداشتتان پیام دهید👇"
SELECT = "⭕️ یک مورد را انتخاب کنید👇"
BACKED = "🔙 بازگشتید"
NEW_UPDATE = "💭 در اپدیت های بعدی اضافه میشود"
CANCELED = "❤ عملیات با موفقیت کنسل شد"
DELETED = "❌ با موفقیت حذف شد"
ADDED = "✅ با موفقیت اضافه شد"
NO_YOU = "⛔ نمیتوانید روی خود کاری کنید"
IS_CREATOR = "⛔ ایشان سازنده ربات است"
USER_EXIST = "👤 این شخص در لیست وجود دارد"
USER_NOT_EXIST = "👤 این شخص در لیست وجود ندارد, دقت کنید"
ENTER_USER_ID = f"🔢 لطفا ایدی عددی را ارسال کنید"
ENTER_TEXT = f"📜 لطفا متن را ارسال کنید : "
ENTER_VALUE = f"📊 لطفا مقدار را وارد کنید : "
ADD_CHANNEL = f"📌 لطفا ابتدا ربات را در کانال ادمین کرده و سپس یک پیام از کانال برای ربات فورارد کنید "
ENTER_URL = f"🔑 لطفا لینک را ارسال کنید : "
PLEASE_START_BOT = "⚠ باید اول ربات را استارت کند"
ENTER_NUMBER = "⛔ فقط مقدار عددی وارد کنید ⛔"
BOT_NOT_ADMIN = "🤖 ربات ادمین نیست"
ERROR = "⁉💔 مشکلی پیش امد لطفا مجدد تلاش کنید و اگر چندمین بار است این پیام را میبینید به برنامه نویس گزارش کنید"
UPDATED = "💥 اپدیت شد"
TEXT_IS_LONG = "❌ تعداد کاراکتر های ارسالی زیاد است لطفا کوتاه تر کنید"
ENTER_MESSAGE = "💎 لطفا پیام خود را ارسال کنید"
SENDING = "📌 درحال ارسال . . ."
CHANNEL_ALREADY_EXIST = "⚠ این کانال وجود دارد لطفا کانال دیگری را ارسال کنید"
JOIN_TO_CHANNELS = "⚠ برای فعالیت در ربات باید عضو کانال های زیر بشوید"
NOT_SEND = "🧶 پیام ارسال نشد, احتمالا ربات را بلاک کرده است"
SOON = "🗿 به زودی اضافه خواهد شد, لذت ببرید"
GET_AGE = "چند سالته عزیز‌م ؟ 🎈"
PLEASE_SEND_AGE = "🚫 دوست عزیز لطفا سن خود را به صورت عددی ارسال کنید"
AGE_GETED = "⚡خب حالا که سنت ثبت شد, فقط میمونه استان و شهرت که بهم بگی تا کارمون تموم بشه !"
YOU_ARE_CHILD = "🍼 شما خیلی بچه اید, لطفا از ربات استفاده نکنید یا در حضور پدر و مادر خود استفاده کنید"
YOU_ARE_OLD = "👴 خجالت بکش با این سن میای توی ربات دوستیابی"
GET_PROVINCE = "📍 از کدوم استان؟"
PROVINCE_GETED = "🚗 خب حالا که استانت ثبت شد, فقط میمونه شهرت که بهم بگی تا کارمون تموم بشه !"
PROVINCE_NOT_FOUND = "🪐 استانی که گفتی پیدا نشد"
GET_CITY = "🗺 و کدوم شهرستان ؟"
CITY_NOT_FOUND = "🔍 شهرستانی که گفتیو پیدا نکردم"
CITY_NOT_FOUND_IN_YOUR_PROVINCE = "🌡 شهرستانی که انتخاب کردی در استانی که قبلا انتخاب کرده بودی نیست"
NAME_IS_LONG = f"🚄 اسمی که انتخاب کردید طولانی است لطفا محدودیت {NAME_LEN_CHAR} کاراکتری را رعایت کنید"
SING_UP_SUCCSESS = "🧸 ثبت نام شما با موفقیت انجام شد"
WELCOME_TO_FRIENDS = "به بخش 👫 دوستان خوش آمدید ❕"
SELECT_FOR_EDIT = "یکی رو برای ویرایش انتخاب کن."
SEND_NAME = "✅ کاربر عزیز نام جدید مورد نظر را ارسال کنید."
SEND_PROFILE_IMAGE = "🏞 عکس پروفایل خود را ارسال کنید."
SEND_AGE = "چند سالته ؟"
SEND_GENDER = "❓ لطفا جنسیت خود را انتخاب کنید 👇"
SEND_PROVINCE = "کدوم استان ؟"
SEND_CITY = "استان شما تغییر کرد, لطفا شهرستان خود را نیز وارد کنید:"
NAME_CHANGED = "نام شما تغییر کرد!"
USERNAME_CHANGED = "نام کاربری شما تغییر کرد!"
ONLY_ENGLISH_NUMBER = "این نام کاربری مجاز نیست."
AGE_MUST_BE_NUMBER = "❌ سن خود را باید به صورت عدد انگلیسی ارسال کنید."
SELECT_AGE_FROM_KEYBOARD = "❌ سن خود را باید از کیبورد زیر انتخاب کنید."
AGE_CHANGED = "سن جدید شما ثبت شد!"
GENDER_CHANGED = "جنسیت جدید شما با موفقیت ثبت شد ✅"
USE_BUTTONS = "❌ کاربر عزیز برای کار با ربات باید از دکمه های زیر استفاده کنید."
PROVINCE_CHANGED = "استان شما تغییر کرد, لطفا شهرستان خود را نیز وارد کنید:"
CITY_CHANGED = "شهر و استان شما تغییر کرد."
DELETE_ACCOUNT_QUESTION = "❌ آیا از انجام این کار اطمینان دارید؟"
PROFILE_IMAGE_CHANGED = "تصویر شما تغییر کرد!"
GPS_CHANGED = "📍 موقعیت مکانی شما عوض شد"
PROFILE_COMPLETED = f"✅ پروفایل شما تکمیل شد و مقدار {PROFILE_COMPLETE_BONUS} به حساب شما افزوده شد."
LIKERS_NOT_FOUND = "❤️ لایک کننده ای یافت نشد"
FOLLOWINGS_NOT_FOUND = "🔗 کسی را دنبال نمیکنید"
FOLLOWERS_NOT_FOUND = "🔗 کسی شمار رو دنبال نمیکند"
BLOCKS_NOT_FOUND = "⛔️ کسی رو بلاک نکردی"
CHAT_HISTORY_NOT_FOUND = "💬 شما با کسی چت نداشته اید"
ANONYMOUS_USER_NOT_FOUND = "کاربر یافت نشد"
ANONYMOUSE_SENDED_MESSAGE = "پیام ناشناس شما برای کاربر مورد نظر ارسال شد"
YOU_HAVE_NEW_MESSAGE = "شما یک پیام ناشناس دارید"
ANONYMOUS_MESSAGE_NOT_FOUND = "پیام ناشناسی یافت نشد"
ANONYMOUS_MESSAGE_READED = "این پیام شما را خواند ☝️"
SEND_REPLY = "با استفاده از دکمه زیر پاسخ را ارسال کنید"
SEND_REPLY_MESSAGE = "پیام خود را ارسال کنید"
ANONYMOUS_MESSAGE_REPLY_SENDED = "پاسخ شما به پیام ناشناس ارسال شد"
SHOW_DOWN = "👇👇👇👇👇"
USER_NOT_FOUND = "کاربر یافت نشد"
YOU_BLOCKED = "شما بلاک شده اید"
USER_IS_BUSY = "کاربر در دسترس نیست لطفا لحظاتی دیگر مجددا اقدام کنید"
SEND_DIRECT_MESSAGE_RULES = f"🔴 لطفا فقط پیام ارسال کنید و تعداد کاراکتر ها بیشتر از {DIRECT_CHAR_MAX} کاراکتر نباشد"
USERS_NOT_FOUND = "🔴 کاربری برای نمایش یافت نشد"
SELECT_PROVINCE_ADVANCED_SEARCH = f"استان های مورد نظرتو انتخاب کن و در آخر گزینه «{InlineButtonString.GET_AGE_RANGE_ADVANCED_SEARCH}» رو بزن 👇"
SELECT_ONE_PROVINCE = "🚫 شما باید حداقل یک استان را انتخاب کنید"
SELECT_USER_LAST_SEEN_RECENTLY = "آخرین زمان حضور کاربر رو انتخاب کن 👇"
SELECT_ORDER_BY = "اولویت ترتیب نمایش لیست کاربران رو انتخاب کن 👇"
IF_ONLINED_SEND_NOTIF_TO_YOU = "📣 در صورت آنلاین شدن کاربر به شما اطلاع داده خواهد شد."
IF_CHAT_ENDED_SEND_NOTIF_TO_YOU = "📣 در صورت اتمام چت ایشان به شما اطلاع داده خواهد شد."
SEARCH_USER_CANCELED = "جست و جو توسط شما کنسل شد"
PRIVATE_CHAT_DEACTIVED = "⚠️ چت خصوصی غیرفعال شد ! ⚠️"
CHAT_HISTORY_DELETED = "چت های شما از پیوی کاربر پاک شد"
USER_IS_SILENT = "کاربر مورد نظرت داره از تنهاییش لذت میبره, فعلا نمیشه بهش درخواست بدی"
REQUEST_EXPIRED = "این درخواست منقضی شده است"
BALANCE_NOT_ENOUGHT = "💰 سکه کافی در حساب شما وجود ندارد"
REPORT_REJECTED = "⛔️ گزارش رد شد"
USER_BANED = "کاربر از ربات بن شد 🙂‍↔️"
PLAN_NOT_FOUND = "پلن انتخاب شده یافت نشد!"
YOU_CANNOT_USE_COMMAND_IN_CHAT = (
    "❌ شما نمی توانید از این دستور در حین چت استفاده کنید\n"
    "<b>📍 دستور های قابل استفاده : </b>\n"
    "/del : روی پیام ریپلای کرده و این دستور را بزنید تا از پیوی طرفین پاک بشه"
)
PAYMENT_DESCRIPTION = (
    "💰 خرید سکه در ربات دوستینو\n\n"

    "با خرید سکه میتوانید از امکانات ویژه ربات استفاده کنید مانند :\n"
    "- ارسال پیام دایرکت\n"
    "- ارسال درخواست چت\n"
    "- اطلاع از آنلاین شدن کاربر\n"
    "- اطلاع از اتمام چت کاربر\n\n"
    "💡 هرچه تعداد سکه بیشتری خریداری کنید، سکه های هدیه بیشتری دریافت خواهید کرد!"
)

DELETE_CHAT_HISTIRY_ERROR = (
    "نمیتوانید از این دستور استفاده کنید\n\n"

    "یا قبلا از این دستور استفاده کرده اید یا تایم استفاده از آن به اتمام رسیده است"
)

PRIVATE_CHAT_ACTIVED = (
    "🤖 پیام سیستم 👇\n\n"

    "✅ چت خصوصی  فعال شد !\n\n"

    "- در هنگام فعال سازی مدیاهای ارسالی شما دیگر قابلیت (فوروارد، اسکرین شات، ذخیره توسط مخاطب) وجود نخواهد داشت !️"
)

USER_SHOWED_YOUR_PROFILE = (
    "🤖 پیام سیستم 👇\n\n"

    "🗣 مخاطبت «پروفایل  دوستینو ِ» تو رو نگاه کرد.\n\n"

    "<code>⚠️ توجه: پروفایل دوستینو اطلاعاتی است که در بخش پروفایل ربات ثبت کرده اید!</code>"
)

BAD_GPS_CITY_NAME = (
    "⚠️‌خطا : لوکیشن ارسالی شما با شهر فعلی خود مطابقت ندارد‌. ❌\n\n"
    
    "لطفا پس از اطمینان مجددا ارسال نمایید ."
)

DELETE_ACCOUNT_ACC = (
    "♻️ حساب شما با موفقیت حذف شد\n"
    "💢 لطفا مجددا ربات را استارت کرده و ثبت نام کنید\n\n"

    f"{Commands.START} {Commands.START} {Commands.START}"
)

SEND_GPS = (
    "❓موقعیت GPS خود را ارسال کنید👇\n\n"

    "⚠️ هنگام ارسال موقعیت مکانی مطمعن شوید GPS موبایل شما روشن است.\n\n"

    "✅ کسی قادر به دیدن موقعیت مکانی شما در ربات نخواهد بود و فقط برای تخمین فاصله و یافتن افراد نزدیک کاربرد خواهد داشت\n\n"

    f"<a href='{SEND_GPS_HELP_URL}'>📚 فیلم اموزش ارسال موقعیت GPS با 2 روش متفاوت (کلیک کنید)</a>"
)

GET_USERNAME = (
    f"نام کاربری که میخوای رو ( بدون @ ) بین {USERNAME_LIMIT_MIN} الی {USERNAME_LIMIT_MAX} کاراکتر برام بفرست\n"
    "یادت باشه که باید حتما با یه حرف انگلیسی شروع شه و با یه حرف یا عدد هم تموم شه !"
)

ANONYMOUS_URL_REPLY = (
    "☝️ پیام بالا رو به دوستات و گروه‌هایی که می‌شناسی فـوروارد کن یا لـینک داخلش رو تو شبکه‌های اجتماعی بذار و توئیت کن، تا بقیه بتونن بهت پیام ناشناس بفرستن. پیام‌ها از طریق همین برنامه بهت می‌رسه.\n\n"

    "اینستاگرام داری و میخوای دنبال کننده های اینستاگرامت برات پیام ناشناس بفرستن؟\n"
    f"پس روی دستور 👈🏻 {Commands.INSTAGRAM_ANONYMOUS_LINK} کلیک کن!"
)

SILENT_MODE = (
    "🔻 حالت سکوت : 🔔 غیر فعال \n\n"

    "_________________\n"
    "💡با فعال شدن حالت سکوت ، درخواست چت دریافت نخواهید کرد."
)

WELCOME = (
f"""
خوش آومدی عزیزم 😍❤️

ورود شمارا به خانواده میلیونی {BOT_NAME} تبریک عرض میکنیم 🌺
"""
)

GET_NAME = (
"""
<b>🌟 خب حالا فقط کافیه یه اسم مستعار برای نمایش در ربات انتخاب کنی تا وارد ربات شیم!</b>

<code>• اسم مستعارتو بفرست</code>
"""
)

HELP_CHAT = (
    "🔹 چگونه بصورت ناشناس چت کنم؟\n\n"

    "فقط کافیه تو منوی ربات <<🔗 به یه ناشناس وصلم کن!>> رو بزنی و یکی از گزینه هارو انتخاب کنی :\n\n"

    "🎲 جستجوی شانسی\n"
    "- بصورت تصادفی به یک نفر وصل میشی (بدون نیاز به سکه💰)\n\n"

    "🛰 جستجوی اطراف\n"
    " - بصورت تصادفی به یک دختر یا پسر که نزدیکته وصل میشی (2 سکه 💰)\n\n"

    "🙎‍♂️جستجوی پسر\n"
    " - بصورت تصادفی به یک پسر وصل میشی ( ۲ سکه💰 )\n\n"

    "🙍‍♀️جستجوی دختر\n"
    " - بصورت تصادفی به یک دختر وصل میشی ( ۲ سکه💰 )\n\n"

    "⚠️ اطلاعات شخصی شما مثل موقعیت GPS یا اسم شما در تلگرام یا عکس پروفایل و.. کاملا مخفی هست و فقط اطلاعاتی که تو ربات ثبت میکنید مانند شهر و عکس(توی ربات) برای کاربرای ربات قابل مشاهده هست.\n\n"

    "🔸 - راهنما : /help"
)

HELP_SEKE = (
    "🔹 سکه یا امتیاز چیست؟"

    "شما با داشتن سکه میتوانید :\n\n"

    "- پیام دایرکت بفرستید (1سکه)\n"
    "- درخواست چت بفرستید(2سکه)\n"
    "- اطلاع از انلاین بودن (1 سکه)\n"
    "- اطلاع از اتمام چت کاربر (1سکه )\n"
    "- از جستجوی پسر  یا جستجوی دختر استفاده کنید(2سکه)\n\n"

    "📢 توجه : سکه فقط در صورتی کسر می شود که درخواست موفق باشد ( مثلا درخواست چت شما توسط کاربر مقابل پذیرفته شود )\n\n"

    "❓روش های بدست آوردن سکه چیست؟\n\n"

    "1️⃣ معرفی دوستان (رایگان) :\n\n"

    "برای افزایش سکه به صورت رایگان بنر لینک⚡️ مخصوص خودت (/link) رو برای دوستات  بفرست و 10 سکه دریافت کن\n\n"

    "- به ازای هرنفری که با لینک⚡️ شما وارد ربات میشه به محض ورود 10 تا سکه و بعد از تکمیل پروفایل  10 سکه دیگر رایگان دریافت میکنی 😎\n\n"

    "2️⃣ خرید سکه بصورت آنلاین :\n\n"
    "‌   میتونی 《افزایش سکه 💰》  رو لمس کنی و بصورت آنلاین سکه خرید بکنی\n\n"

    "🔸 - راهنما : /help"
)

HELP_GPS = (
"""🔹چگونه افراد نزدیکمو پیدا کنم؟

برای دیدن لیست افراد نزدیکت فقط کافیه 《📍پیدا کردن افراد نزدیک با GPS》 رو لمس کنی.

- جستجوی افراد نزدیک کاملا رایگان هست (بدون نیاز به سکه)


برای مشاهده کردن و یا چت کردن با افراد نزدیکت کافیه توی لیست روی آیدی شون بزنی تا پروفایلشونو ببینی.
📢 توجه : امکان مشاهده موقعیت کاربران وجود ندارد و فقط فاصله آنها نمایش داده می شود.

🔸 - راهنما : /help"""
)

HELP_PROFILE = (
"""
🔹پروفایل چیست؟

- برای دیدن پروفایل خودت کافیه 《👤 پروفایل》 رو لمس کنی.
- برای دیدن پروفایل کسی که باهاش چت میکنی کافیه 《◻️ مشاهده پروفایل این مخاطب ◻️ 》 رو لمس کنی.

- برای دیدن پروفایل هرکاربر کافیه روی آیدیش تو ربات بزنی.

📢 آیدی چیست؟ کد اختصاصی هر کاربر که با زدن آن پروفایل کاربر نمایش داده میشود و به صورت /user_X است.

- پروفایل هر کاربر شامل اطلاعاتی که تو ربات ثبت کرده (نام،سن،جنسیت،شهر،عکس) و تاریخ حضورش تو ربات و فاصلش با شمامیشه.

برای ارسال پیام دایرکت یا درخواست چت برای هر کاربر ابتدا باید پروفایلش رو مشاهده کنی و سپس دکمه پیام دایرکت یا درخواست چت رو بزنی.

🔸 - راهنما : /help
"""
)

HELP_SEND_CHAT = (
"""
🔹پیام دایرکت چیست؟

با پیام دایرکت میتونی بصورت آنی به کاربر پیام متنی ارسال بکنی حتی اگه درحال چت کردن باشه !

فقط کافیه وقتی پروفایل کاربر رو مشاهده میکنی روی گزینه 《📨 پیام دایرکت》 بزنی و متن پیامتو بفرستی.

- درصورت ارسال پیام دایرکت 1 سکه ازت کم میشه
- این پیام همون لحظه ارسال میشه و بعدا تو ربات آرشیو نمیشه.

📢 توجه : متن پیام حداکثر میتونه 200 حرف باشه و اگه متنی که ارسال میکنی بیشتر از 200 حرف بود فقط 200 حرف اولش ارسال میشه.

💥 قابلیت ویژه پیام دایرکت : درصورتی که کاربر دریافت کننده ، ربات را بلاک کرده باشد پیام دایرکت به محض آنبلاک شدن کاربر به او ارسال میگردد تا حتما پیام دایرکت را مشاهده کند.

🔸 - راهنما : /help
"""
)

HELP_DIRECT = (
"""
🔹پیام دایرکت چیست؟

با پیام دایرکت میتونی بصورت آنی به کاربر پیام متنی ارسال بکنی حتی اگه درحال چت کردن باشه !

فقط کافیه وقتی پروفایل کاربر رو مشاهده میکنی روی گزینه 《📨 پیام دایرکت》 بزنی و متن پیامتو بفرستی.

- درصورت ارسال پیام دایرکت 1 سکه ازت کم میشه
- این پیام همون لحظه ارسال میشه و بعدا تو ربات آرشیو نمیشه.

📢 توجه : متن پیام حداکثر میتونه 200 حرف باشه و اگه متنی که ارسال میکنی بیشتر از 200 حرف بود فقط 200 حرف اولش ارسال میشه.

💥 قابلیت ویژه پیام دایرکت : درصورتی که کاربر دریافت کننده ، ربات را بلاک کرده باشد پیام دایرکت به محض آنبلاک شدن کاربر به او ارسال میگردد تا حتما پیام دایرکت را مشاهده کند.

🔸 - راهنما : /help
"""
)

HELP_ONW = (
"""
🔹 اطلاع رسانی آنلاین شدن مخاطب

با این قابلیت وقتی که کاربر مورد نظرت آنلاین شد ، بهت اطلاع رسانی میشه.

- درصورت فعال کردن این قابلیت برای هر کاربر 1 💰سکه ازت کم میشه
- این قابلیت یکبار فعال میشه و برای اطلاع رسانی دوباره باید یکبار دیگه فعالش کنی.
- اگه بعد از 10 روز کاربر مورد نظرت آنلاین نشد این قابلیت غیر فعال میشه.

🔴 برای فعال کردن این قابلیت گزینه <<🔔 به محض آنلاین شدن  اطلاع بده >> توی پروفایل کاربر مورد نظرت رو بزن .
(در صورتی که این گزینه وجود نداره یا کاربر آنلاینه و یا این قابلیت رو قبلا براش فعال کردی)


🔸 - راهنما : /help
"""
)

HELP_CHW = (
"""
🔹 اطلاع رسانی اتمام چت مخاطب

با این قابلیت وقتی که کاربر مورد نظرت چتش با مخاطبش تموم بشه ، بهت اطلاع رسانی میشه.

- درصورت فعال کردن این قابلیت برای هر کاربر 1 💰سکه ازت کم میشه
- این قابلیت یکبار فعال میشه و برای اطلاع رسانی دوباره باید یکبار دیگه فعالش کنی.
- اگه بعد از 10 روز چت کاربر مورد نظرت تموم نشد این قابلیت غیر فعال میشه.

🔴 برای فعال کردن این قابلیت گزینه << چت کردنش تموم شد بهم خبر بده 🔊>> توی پروفایل کاربر مورد نظرت رو بزن .
(در صورتی که این گزینه وجود نداره یا کاربر درجال چت نیست و یا این قابلیت رو قبلا براش فعال کردی)

🔸 - راهنما : /help
"""
)

HELP_CONTACTS = (
"""
🔹  دنبال کردن چیست ؟

با قابلیت دنبال کردن می تونی مخاطب هاتو تو ربات داشته باشی و گمشون نکنی !

- برای دیدن لیست دنبال کننده ها (فالور) خودت کافیه 《👫 دوستان》 رو از منوی ربات انتخاب کنی و <<👫 اونایی که فالو کردم ♡>> رو لمس کنی.
و یا << /followers >> رو از منوی میانبر ها انتخاب کنی.

برای اضافه کردن کاربر به لیست فالور گزینه <<🚶‍♂️دنبال کردن >> رو تو پروفایلش بزن.

🔸 - راهنما : /help
"""
)

HELP_DEL_MESSAGE = (
f"""
🔹  آموزش حذف پیام در چت

هر پیامی که تو چت فرستادی و میخوای حذفش کنی کافیه ریپلایش کنی و کلمه «{TextButtonsString.DELETE_MESSAGE_IN_CHAT}» یا دستور  «  {Commands.DELETE_MESSAGE_IN_CHAT} » رو تایپ کنی تا از چت مخاطبت حذف بشه.

🔸 - راهنما : /help
"""
)

HELP_DEL_ACCOUNT = (
"""
🔹 آموزش حذف حساب کاربری در ربات

اگه میخوای همه اطلاعات کاربریت داخل ربات پاک بشه، میتونی از این دستور استفاده کنی تا به طور کامل از سرور ما حذف بشه.

🔸 - راهنما : /help
"""
)

MANUAL_SEARCH_HELP = (
"""
همین الان برای چت سریع با جنس مخالف☝🏻《 جستجوی شانسی 》☝🏻رو بزن و شانستو امتحان کن !

🤔 توصیه میکنم قبل از استفاده حتما راهنمای بخش چت ناشناس  (/help_chat) رو بخونی.
"""
)

# endregion
