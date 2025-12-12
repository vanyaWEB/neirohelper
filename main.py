import asyncio
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from utils.logger import setup_logger
from config import BOT_TOKEN

from handlers.start import router as start_router
from handlers.chat_flow import router as chat_router
from handlers.media_examples import router as media_router


logger = setup_logger()  # теперь logger НЕ None


async def main():
    bot = Bot(token=BOT_TOKEN, parse_mode=ParseMode.HTML)
    dp = Dispatcher()

    dp.include_router(start_router)
    dp.include_router(chat_router)
    dp.include_router(media_router)

    logger.info("🤖 Бот запущен. Ожидание сообщений...")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
