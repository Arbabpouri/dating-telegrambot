# coded with Love by Mohammad Mahdi Arbabpouri
import os
from dotenv import load_dotenv
from buttons.commands import Commands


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


API_ID = get_env_int("API_ID")
API_HASH = get_env_str("API_HASH")
BOT_TOKEN = get_env_str("BOT_TOKEN")
SESSION_NAME = os.getenv("SESSION_NAME", fr"/opt/{BOT_TOKEN.split(':')[0]}")
BOT_NAME = os.getenv("BOT_NAME", "🎭 دوستینو")
DEFAULT_ADMINS_USER_ID = {
    int(admin_id)
    for admin_id in os.getenv("DEFAULT_ADMINS_USER_ID", "").split(",")
    if admin_id.strip()
}
CREATOR_USER_ID = get_env_int("CREATOR_USER_ID")
SUPPORT_USERNAME = os.getenv("SUPPORT_USERNAME", "DoostinoSP")
ADS_SUPPORTER = os.getenv("ADS_SUPPORTER", "Doostino_Ad")
REFERRAL_IMAGE_ADDRESS = r"./images/settings/referral.png"
BOY_DEFAULT_PROFILE = r"./images/settings/boy.png"
GIRL_DEFAULT_PROFILE = r"./images/settings/girl.png"
DEFAULT_SUPPORT_CHANNEL_URL = os.getenv("DEFAULT_SUPPORT_CHANNEL_URL", "t.me/")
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
SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT = int(os.getenv("SHOW_LIKERS_FOLLERS_FOLLOWINGS_LIMIT", 10))
SEND_GPS_HELP_URL = os.getenv("SEND_GPS_HELP_URL", "https://t.me/")
COIN_PLANS = {
    '0': (50, 150),
    '1': (100, 300),
    '2': (250, 750),
    '3': (500, 1500),
    '4': (1000, 3000)
}

REDIS_URL = os.getenv("REDIS_URL", "127.0.0.1")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_PASSWOARD = os.getenv("REDIS_PASSWOARD")


DEFAULT_RULES_TEXT = (
f"""
🚫 قوانین استفاده از {BOT_NAME}

موارد زیر باعث مسدود شدن دائمی کاربر خواهد شد

1️⃣ تبلیغات سایت ها ربات ها و کانال ها

2️⃣ ارسال هرگونه محتوای غیر اخلاقی

3️⃣ ایجاد مزاحمت برای کاربران

4️⃣ پخش شماره موبایل یا اطلاعات شخصی دیگران

5️⃣ محتوای غیر اخلاقی و یا توهین آمیز در پروفایل {BOT_NAME}

6️⃣ ثبت جنسیت اشتباه در پروفایل

7️⃣ تهدید و جا زدن خود بعنوان مدیر ربات یا پلیس فتا !

برای گزارش عدم رعایت قوانین می توانید با لمس 《 ⛔️ گزارش کردن 》 در پروفایل، کاربر را گزارش کنید.

👈درصورت گزارش صحیح کاربر متخلف 💰 5 سکه بعنوان هدیه دریافت میکنید.

🔸 - راهنما : {Commands.HELP}
"""
)

DEFAULT_HELP_TEXT = (
f"""
🔹راهنمای استفاده از ربات:

من اینجام که کمکت کنم! برای دریافت راهنمایی در مورد هر موضوع، کافیه دستور آبی رنگی که مقابل اون سوال هست رو لمس کنی:

⁉️ چگونه بصورت ناشناس چت کنم؟ {Commands.HELP_CHAT}

⁉️ سکه یا امتیاز چیست؟ {Commands.HELP_SEKE}

⁉️ چگونه افراد نزدیکمو پیدا کنم؟ {Commands.HELP_GPS}

⁉️ پروفایل چیست؟ {Commands.HELP_PROFILE}

⁉️ چگونه درخواست چت بفرستم؟ {Commands.HELP_SEND_CHAT}

⁉️ پیام دایرکت چیست؟ {Commands.HELP_DIRECT}

⁉️ اطلاع رسانی آنلاین شدن مخاطب {Commands.HELP_ONW}

⁉️ اطلاع رسانی اتمام چت مخاطب {Commands.HELP_CHW}

⁉️ دنبال کردن چیست ؟ {Commands.HELP_CONTACTS}

⁉️ آموزش حذف پیام در چت {Commands.DELETE_MESSAGE_IN_CHAT}

⁉️ آموزش حذف اکانت در ربات {Commands.HELP_DEL_ACCOUNT}

⚖️ قوانین استفاده از ربات {Commands.RULES}

👨‍💻 ارتباط با پشتیبانی ربات:
@{SUPPORT_USERNAME}
"""
)
