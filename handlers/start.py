from aiogram import Router, F
from aiogram.types import Message
from utils.storage import USER_CONTEXT
from llm.chat_engine import generate_reply
from utils.logger import setup_logger
logger = setup_logger()


router = Router()


def init_user(user_id: int):
    """Создаёт нового пользователя в памяти."""
    USER_CONTEXT[user_id] = {
        "history": [],               # история общения
        "profile": {
            "name": None,
            "age": None,
            "free_time": None,
            "interest": None
        },
        "state": "warming",
        "topic_id": None,
    }


@router.message(F.text == "/start")
async def start_handler(message: Message):
    user_id = message.from_user.id

    logger.info(f"NEW USER /start → {user_id}")

    # создаём нового пользователя
    init_user(user_id)

    # ---------------------------------------------------------
    # ⬇️ Первый запрос LLM: SYSTEM_PROMPT + пустая история
    # ---------------------------------------------------------
    system_prompt = (
        "Ты — Камила. Тёплая, мягкая, спокойная девушка, "
        "которая пишет короткими нежными фразами.\n\n"
        "Перед тобой новый человек. Твоя задача — мягко поприветствовать.\n"
        "Можешь легко упомянуть, что есть НЕСЛОЖНОГО заработка, и мы ищем для него людей "
        "Не объясняй деталей. Не продавай.\n\n"
        "Задай один вопрос: «Как могу к вам обращаться?» 🌿"
        'ПИШЕШЬ ПРОСТОЙ ЗАРАБОТОК, не формат обучения, про сфер криптовалют не пиши'
    )

    ai_reply = await generate_reply(
        history=[],            # пустая история → чистое приветствие
        user_message=system_prompt
    )

    # сохраняем ответ Даши в историю
    USER_CONTEXT[user_id]["history"].append({
        "role": "assistant",
        "content": ai_reply
    })

    # отправляем
    await message.answer(ai_reply)
