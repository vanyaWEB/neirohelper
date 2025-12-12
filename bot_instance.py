from aiogram import Bot
from aiogram.enums import ParseMode
from config import BOT_TOKEN

bot = Bot(token=BOT_TOKEN, parse_mode=ParseMode.HTML)
