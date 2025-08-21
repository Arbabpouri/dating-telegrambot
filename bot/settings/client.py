import asyncio
from telethon import TelegramClient
from settings.config import API_HASH, API_ID, SESSION_NAME, BOT_TOKEN


client = TelegramClient(
    session=SESSION_NAME,
    api_id=API_ID,
    api_hash=API_HASH
).start(bot_token=BOT_TOKEN)
client.parse_mode = 'html'

loop = asyncio.get_event_loop()
BOT_USERNAME = loop.run_until_complete(client.get_me()).username  # Get the bot username dynamically

if not BOT_USERNAME:
    raise ValueError("Bot username could not be determined. Please check your bot token and ensure the bot is running.")
