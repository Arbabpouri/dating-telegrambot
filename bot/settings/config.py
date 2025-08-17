# coded with Love by Mohammad Mahdi Arbabpouri
import os
from dotenv import load_dotenv

load_dotenv()


def get_env_int(key, default=None):
    """Get environment variable as integer with better error handling"""
    value = os.getenv(key)
    if value is None or value == "":
        if default is not None:
            return default
        raise ValueError(f"Required environment variable '{key}' is not set or empty")
    try:
        return int(value)
    except ValueError:
        raise ValueError(
            f"Environment variable '{key}' must be a valid integer, got: '{value}'"
        )


def get_env_str(key, default=None):
    """Get environment variable as string with better error handling"""
    value = os.getenv(key, default)
    if value is None or (value == "" and default is None):
        raise ValueError(f"Required environment variable '{key}' is not set or empty")
    return value


SESSION_NAME = os.getenv("SESSION_NAME", "DustinoBot")
API_ID = get_env_int("API_ID")
API_HASH = get_env_str("API_HASH")
BOT_TOKEN = get_env_str("BOT_TOKEN")
BOT_USERNAME = os.getenv("BOT_USERNAME", "DustinoBot")
BOT_NAME = os.getenv("BOT_NAME", "🎭 دوستینو")
DEFAULT_ADMINS_USER_ID = {
    int(admin_id)
    for admin_id in os.getenv("DEFAULT_ADMINS_USER_ID", "").split(",")
    if admin_id.strip()
}
CREATOR_USER_ID = get_env_int("CREATOR_USER_ID")
SUPPORT_USERNAME = os.getenv("SUPPORT_USERNAME", "Jarrare")
REFERRAL_IMAGE_ADDRESS = r"./images/settings/referral.png"
BOY_DEFAULT_PROFILE = r"./images/settings/boy.png"
GIRL_DEFAULT_PROFILE = r"./images/settings/girl.png"
DEFAULT_SUPPORT_CHANNEL_URL = os.getenv(
    "DEFAULT_SUPPORT_CHANNEL_URL", "t.me/MohammadMahdiArbabpouri"
)
DEFAULT_ENTRY_PRIZE = int(os.getenv("DEFAULT_ENTRY_PRIZE", 10))
PROFILE_COMPLETE_BONUS = int(os.getenv("PROFILE_COMPLETE_BONUS", 5))
DEFAULT_REFERRAL_BONUS = int(os.getenv("DEFAULT_REFERRAL_BONUS", 1000))
TEXT_LONG = int(os.getenv("TEXT_LONG", 3000))
MEDIA_CHANNEL = get_env_int("MEDIA_CHANNEL")
ANONYMOUS_MEDIAS_CHANNEL = get_env_int("ANONYMOUS_MEDIAS_CHANNEL")
REPORT_CHANNEL = get_env_int("REPORT_CHANNEL")
ADVANCED_SEARCH_LOG_CHANNEL = get_env_int("ADVANCED_SEARCH_LOG_CHANNEL")
DIRECT_CHAR_MAX = int(os.getenv("DIRECT_CHAR_MAX", 200))
AGE_MIN = int(os.getenv("AGE_MIN", 13))
AGE_MAX = int(os.getenv("AGE_MAX", 68))
NAME_LEN_CHAR = int(os.getenv("NAME_LEN_CHAR", 30))
CHAT_LEN_CHAR = int(os.getenv("CHAT_LEN_CHAR", 200))
USERNAME_LIMIT_MIN = int(os.getenv("USERNAME_LIMIT_MIN", 7))
USERNAME_LIMIT_MAX = int(os.getenv("USERNAME_LIMIT_MAX", 12))
PROFILE_IMAGE_VOLUME_LIMIT = int(os.getenv("PROFILE_IMAGE_VOLUME_LIMIT", 1024))  # kb
ACC_CHAT_REQUSET_TIME_LIMIT = int(os.getenv("ACC_CHAT_REQUSET_TIME_LIMIT", 5))  # minute
SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT = int(
    os.getenv("SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT", 10)
)
SEND_GPS_HELP_URL = os.getenv("SEND_GPS_HELP_URL", "https://t.me/ModernYar")

REDIS_URL = os.getenv("REDIS_URL", "127.0.0.1")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_PASSWOARD = os.getenv("REDIS_PASSWOARD")


DEFAULT_RULES_TEXT = """
🚫 قوانین استفاده از چتوگرام

موارد زیر باعث مسدود شدن دائمی کاربر خواهد شد

1️⃣ تبلیغات سایت ها ربات ها و کانال ها

2️⃣ ارسال هرگونه محتوای غیر اخلاقی

3️⃣ ایجاد مزاحمت برای کاربران

4️⃣ پخش شماره موبایل یا اطلاعات شخصی دیگران

5️⃣ محتوای غیر اخلاقی و یا توهین آمیز در پروفایل چتوگرام

6️⃣ ثبت جنسیت اشتباه در پروفایل

7️⃣ تهدید و جا زدن خود بعنوان مدیر ربات یا پلیس فتا !

برای گزارش عدم رعایت قوانین می توانید با لمس 《 🚫 گزارش کاربر 》 در پروفایل، کاربر را گزارش کنید.

👈درصورت گزارش صحیح کاربر متخلف 💰 5 سکه بعنوان هدیه دریافت میکنید.

🔸 - راهنما : /help
"""

DEFAULT_HELP_TEXT = f"""
🔹راهنمای استفاده از ربات:

من اینجام که کمکت کنم! برای دریافت راهنمایی در مورد هر موضوع، کافیه دستور آبی رنگی که مقابل اون سوال هست رو لمس کنی:

⁉️ چگونه بصورت ناشناس چت کنم؟ /help_chat

⁉️ سکه یا امتیاز چیست؟ /help_seke

⁉️ چگونه افراد نزدیکمو پیدا کنم؟ /help_gps

⁉️ پروفایل چیست؟ /help_profile

⁉️ چگونه درخواست چت بفرستم؟ /help_sendchat

⁉️ پیام دایرکت چیست؟ /help_direct

⁉️ اطلاع رسانی آنلاین شدن مخاطب /help_onw

⁉️ اطلاع رسانی اتمام چت مخاطب /help_chw

⁉️ دنبال کردن چیست ؟ /help_contacts

⁉️ آموزش حذف پیام در چت /help_deleteMessage

⁉️ آموزش حذف اکانت در ربات /help_deleteAccount

⚖️ قوانین استفاده از ربات /rules

👨‍💻 ارتباط با پشتیبانی ربات:
@{SUPPORT_USERNAME}
"""
