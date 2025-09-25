from telethon import Button
from buttons.inline_buttons import InlineButtons
from settings.config import SUPPORT_USERNAME, ADS_SUPPORTER
from settings.database import ChannelModel



class UrlButtonString:
    CONTACT_US = "👨‍💻 ارتباط با پشتیبانی"
    AD_SUPPORTER = "📢 اسپانسری و تبلیغات"


class UrlButtons:
    
    CONTACT_US = (
        (
            Button.url(text=UrlButtonString.CONTACT_US, url=f"t.me/{SUPPORT_USERNAME}"),
        ),
        (
            Button.url(text=UrlButtonString.AD_SUPPORTER, url=f"t.me/{ADS_SUPPORTER}"),
        )
    )
    
    
    @staticmethod
    async def channels_locked(channels: list[ChannelModel], invited_user_id: int | None = None):
                
        buttons = []

        for channel in channels:
            
            buttons.append(
                (
                    Button.url(text=channel.channel_name, url=channel.channel_url),
                )
            )

        buttons.append(
            (
                InlineButtons.check_joined(invited_user_id),
            )
        )

        return buttons
