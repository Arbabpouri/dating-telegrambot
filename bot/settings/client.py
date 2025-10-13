import asyncio
from telethon.tl.functions.bots import SetBotCommandsRequest
from telethon.tl.types import BotCommandScopeDefault, BotCommand
from telethon import TelegramClient
from buttons.commands import Commands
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

# set default commands
loop.run_until_complete(client(SetBotCommandsRequest(
        scope=BotCommandScopeDefault(),
        lang_code='en',
        commands=[
            BotCommand(command=Commands.START.replace('/', ''), description='شروع مجدد'),
            BotCommand(command=Commands.HELP.replace('/', ''), description='راهنما'),
            BotCommand(command=Commands.RULES.replace('/', ''), description='قوانین ربات'),
            BotCommand(command=Commands.SILENT.replace('/', ''), description='حالت سکوت'),
        ]
    )
))