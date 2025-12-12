import asyncio
from aiogram import Router
from aiogram.types import Message

from bot_instance import bot
from llm.chat_engine import generate_reply
from llm.intent_analyzer import analyze_intent
from llm.profile_analyzer import analyze_profile

from config import ALL_USERS_CHAT_ID, HOT_USERS_CHAT_ID
from utils.storage import USER_CONTEXT, HOT_TOPICS
from utils.logger import setup_logger
import random
import asyncio
logger = setup_logger()
router = Router()
# ======================================================
#  🎬 Реалистичная имитация печатания
# ======================================================
async def typing_effect(chat_id: int, text: str):
    speed = random.uniform(18, 26)  # символов в секунду
    delay = min(4, len(text) / speed)
    await bot.send_chat_action(chat_id=chat_id, action="typing")
    await asyncio.sleep(delay)


# ======================================================
#   Создание профиля пользователя
# ======================================================
def ensure_user(user_id: int):
    """Создаёт пустой профиль, если пользователь первый раз пишет."""
    if user_id not in USER_CONTEXT:
        USER_CONTEXT[user_id] = {
            "history": [],
            "profile": {
                "name": None,
                "age": None,
                "city": None,
                "free_time": None,
                "interest": None,
            },
            "state": "warming",
            "deep_profile": None,
            "topic_all": None,
            "topic_hot": None,
            "stopped": False,            # ← менеджер отключил автоответы
        }


# ======================================================
#   Формирование кликабельного имени
# ======================================================
def format_user_display(message: Message) -> str:
    if message.from_user.username:
        return f"@{message.from_user.username}"
    return f'<a href="tg://user?id={message.from_user.id}">пользователь</a>'


# ======================================================
#   Создание топика в группе
# ======================================================
async def ensure_topic(group_id: int, user_id: int, prefix: str) -> int:
    key = "topic_all" if group_id == ALL_USERS_CHAT_ID else "topic_hot"

    if USER_CONTEXT[user_id].get(key):
        return USER_CONTEXT[user_id][key]

    topic = await bot.create_forum_topic(
        group_id,
        name=f"{prefix} {user_id}"
    )

    USER_CONTEXT[user_id][key] = topic.message_thread_id
    return topic.message_thread_id


# ======================================================
#   Форматированный вывод профиля
# ======================================================
def render_profile(profile: dict) -> str:
    if not profile:
        return "<i>Профиль ещё формируется…</i>"

    return (
        f"├ Имя: {profile.get('name')}\n"
        f"├ Возраст: {profile.get('age')}\n"
        f"├ Город: {profile.get('city')}\n"
        f"├ Свободное время: {profile.get('free_time')}\n"
        f"├ Интерес: {profile.get('interest')}\n"
        f"├ Доверие: {profile.get('trust_level', '–')}\n"
        f"├ Сомнение: {profile.get('doubt_probability', '–')}\n"
        f"└ Вероятность интереса: {profile.get('interest_probability', '–')}"
    )



async def check_stop_command(message: Message):
    """
    STOP пишут менеджеры в группе.
    Сообщение должно уйти НЕ в группу, а пользователю в личку.
    """

    if not message.text:
        return False

    text = message.text.lower().strip()

    if text not in ("стоп", "/stop"):
        return False

    # Определяем user_id по названию топика
    thread_id = message.message_thread_id

    # Ищем пользователя по его topic_all или topic_hot
    target_user = None
    for uid, ctx in USER_CONTEXT.items():
        if ctx.get("topic_all") == thread_id or ctx.get("topic_hot") == thread_id:
            target_user = uid
            break

    if not target_user:
        return False  # топик пустой — ничего не делаем

    # Отключаем автоответы
    USER_CONTEXT[target_user]["stopped"] = True

    # ОТПРАВЛЯЕМ СООБЩЕНИЕ ИМЕННО ПОЛЬЗОВАТЕЛЮ!
    await bot.send_message(
        chat_id=target_user,
        text=(
            "Я приостанавливаю ответы 💛\n"
            "Менеджер запросил с вами связь — он скоро напишет 🌿"
        )
    )
    await message.answer(
        "Я останавливаю ответы 💛\n"
        "Свяжитесь с пользователем."
    )

    return True



# ======================================================
#   Отправка в ALL USERS (в топик)
# ======================================================
async def send_to_group_all(msg_user: Message, user_text: str, ai_text: str, deep_profile: dict):
    user_id = msg_user.from_user.id
    display = format_user_display(msg_user)

    topic_id = await ensure_topic(ALL_USERS_CHAT_ID, user_id, "💬 USER")

    msg = (
        f"<b>👤 {display}</b> <code>{user_id}</code>\n\n"
        f"<b>Сообщение:</b>\n{user_text}\n\n"
        f"<b>🤖 Ответ Камилы:</b>\n{ai_text}\n\n"
        f"<b>📊 Профиль:</b>\n<pre>{render_profile(deep_profile)}</pre>"
    )

    await bot.send_message(
        ALL_USERS_CHAT_ID,
        msg,
        message_thread_id=topic_id,
        parse_mode="HTML"
    )


# ======================================================
#   Отправка в HOT-группу (в топик)
# ======================================================
async def send_to_group_hot(msg_user: Message, user_text: str, ai_text: str, deep_profile: dict):
    user_id = msg_user.from_user.id
    display = format_user_display(msg_user)

    topic_id = await ensure_topic(HOT_USERS_CHAT_ID, user_id, "🔥 HOT")

    msg = (
        f"<b>🔥 Прогретый пользователь</b>\n"
        f"{display} <code>{user_id}</code>\n\n"
        f"<b>Сообщение:</b>\n{user_text}\n\n"
        f"<b>Ответ Камилы:</b>\n{ai_text}\n\n"
        f"<b>📊 Профиль:</b>\n<pre>{render_profile(deep_profile)}</pre>"
    )

    await bot.send_message(
        HOT_USERS_CHAT_ID,
        msg,
        message_thread_id=topic_id,
        parse_mode="HTML"
    )

# ======================================================
#                  CHAT FLOW ДАШИ
# ======================================================

@router.message()
async def chat_flow(message: Message):

    # 0) Менеджер пишет STOP внутри группы → отключаем пользователя
    if message.chat.id in (ALL_USERS_CHAT_ID, HOT_USERS_CHAT_ID):
        return await check_stop_command(message)

    # 1) Нет текста → ничего не делаем
    if not message.text:
        return

    user_id = message.from_user.id
    user_text = message.text.strip()

    ensure_user(user_id)

    # 2) Менеджер ранее отключил автоответы
    if USER_CONTEXT[user_id].get("stopped", False):
        return

    logger.info(f"[{user_id}] {user_text}")

    # 3) Сохраняем сообщение пользователя
    USER_CONTEXT[user_id]["history"].append({
        "role": "user",
        "content": user_text
    })
    USER_CONTEXT[user_id]["history"] = USER_CONTEXT[user_id]["history"][-20:]

    # 4) Анализ намерений (interested / doubt / ready_to_transfer)
    intent = await analyze_intent(USER_CONTEXT[user_id]["history"])
    USER_CONTEXT[user_id]["state"] = intent["state"]

    # 5) Глубокий анализ профиля
    deep_profile = await analyze_profile(USER_CONTEXT[user_id]["history"])
    USER_CONTEXT[user_id]["deep_profile"] = deep_profile

    # Обновление краткого профиля
    simple_profile = USER_CONTEXT[user_id]["profile"]
    for field in simple_profile:
        if deep_profile.get(field):
            simple_profile[field] = deep_profile[field]

    # 6) Генерация ответа "Даши"
    try:
        ai_reply = await generate_reply(
            history=USER_CONTEXT[user_id]["history"],
            user_message=user_text
        )
    except Exception as e:
        logger.error(f"LLM ERROR → {e}")
        return await message.answer(
            "Иногда я чуть-чуть задумываюсь… 🌿 Попробуйте ещё раз, пожалуйста 💛"
        )

    # 7) Красивый эффект печати
    await typing_effect(message.chat.id, ai_reply)

    # Отправляем
    await message.answer(ai_reply)
    from handlers.media_examples import (
        dashas_reply_requests_examples,
        send_examples_grouped
    )

    # Если Даша сама предложила показать примеры → отправляем
    if dashas_reply_requests_examples(ai_reply):
        await send_examples_grouped(message)

    # 8) Сохраняем ответ Даши в историю
    USER_CONTEXT[user_id]["history"].append({
        "role": "assistant",
        "content": ai_reply
    })

    # 9) Лог в группу ALL USERS
    await send_to_group_all(message, user_text, ai_reply, deep_profile)

    # 10) Лог в HOT-группу ТОЛЬКО если пользователь реально заинтересован
    if (
        intent["state"] in ("interested", "ready_to_transfer")
        or deep_profile.get("interest_probability", 0) >= 0.65
        or deep_profile.get("trust_level", 0) >= 0.65
    ):
        await send_to_group_hot(message, user_text, ai_reply, deep_profile)
