from telethon import Button
from typing import Optional
from models import ProvinceModel, CityModel
from settings.config import AGE_MIN, AGE_MAX

class TextButtonsString:
    MY_ACCOUNT = "پروفایل من 👤"
    DEPOSIT_PANEL = "افزایش سکه 💰"
    RULES = "⚖️|قوانین|⚖️"
    HELP = "📄 راهنما"
    CONTACT_US = "☎️|ارتباط با پشتیبانی|☎️"
    REFERRAL = "🚸 دعوت دوستان - سکه رایگان"
    BACK_TO_START = "🔙|بازگشت به منو|🔙"
    SEARCH_PREMIUM_USERS = "🗨 جستجوی ویژه‌ 🗨"
    MANUAL_SEARCH = "🔗 به یه ناشناس وصلم کن!"
    USERS_SEARCH = "🔍 جستجوی کاربران 🔎"
    ANONEYMOUS_LINK = "لینک ناشناس من 📬"
    IM_BOY = "پسر 🙋🏻‍♂️ هستم"
    IM_GIRL = "دختر 🙋🏻‍♀️ هستم"
    CANCEL_USER = "❌ لغو"
    GET_GPS = "📍 ارسال موقعیت مکانی فعلی"
    END_CHAT = "🚫 پایان چت"
    SHOW_PROFILE = "مشاهده پروفایل مخاطب 👀"
    ACTIVE_PRIVATE_CHAT = "فعال سازی چت خصوصی 🔐"
    DEACTIVE_PRIVATE_CHAT = "غیر فعال سازی چت خصوصی 🔐"
    DELETE_MESSAGE_IN_CHAT = "حذف"


class TextButtons:
    
    @staticmethod
    def ages():
        
        buttons = [Button.text(str(i), single_use=False, resize=True) for i in range(AGE_MIN, AGE_MAX)]
        sorted_buttons = [buttons[i:i+7] for i in range(0, len(buttons), 7)]
        return sorted_buttons
    
    @staticmethod
    def provinces_or_citys_items(provinces_or_citys: list[ProvinceModel]):
        buttons = [Button.text(province.name, resize=True, single_use=False) for province in provinces_or_citys]
        sorted_buttons = [buttons[i:i+3] for i in range(0, len(buttons), 3)]
        return sorted_buttons
    
    @staticmethod
    def chat_buttons(private_chat: bool = False):

        return (
            (
                Button.text(text=TextButtonsString.SHOW_PROFILE, resize=True, single_use=False),
            ),
            (
                Button.text(text=TextButtonsString.DEACTIVE_PRIVATE_CHAT if private_chat else TextButtonsString.ACTIVE_PRIVATE_CHAT, resize=True, single_use=False),
            ),
            (
                Button.text(text=TextButtonsString.END_CHAT, resize=True, single_use=False),
            ),
        )


    START_MENU = (
        
        (
            Button.text(text=TextButtonsString.MANUAL_SEARCH, resize=True, single_use=False),
        ),
        (
            Button.text(text=TextButtonsString.USERS_SEARCH, resize=True, single_use=False),
            Button.text(text=TextButtonsString.SEARCH_PREMIUM_USERS, resize=True, single_use=False),
        ),
        (
            Button.text(text=TextButtonsString.MY_ACCOUNT, resize=True, single_use=False),
            Button.text(text=TextButtonsString.DEPOSIT_PANEL, resize=True, single_use=False),
            Button.text(text=TextButtonsString.HELP, resize=True, single_use=False),
        ),
        (
            Button.text(text=TextButtonsString.REFERRAL, resize=True, single_use=False),
        ),
        (
            Button.text(text=TextButtonsString.ANONEYMOUS_LINK, resize=True, single_use=False),
        )   
    )
    
    GENDERS = (
        (
            Button.text(text=TextButtonsString.IM_BOY, resize=True, single_use=False),
            Button.text(text=TextButtonsString.IM_GIRL, resize=True, single_use=False),
        ),
    )
    
    CANCEL_USER = (
        Button.text(text=TextButtonsString.CANCEL_USER, resize=True, single_use=False),
    )

    GET_GPS = (
        (
            Button.request_location(text=TextButtonsString.GET_GPS, resize=True, single_use=False),
        ),
        CANCEL_USER
    )

    
