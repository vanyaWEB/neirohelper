import os
from aiogram import Router, F
from aiogram.types import Message, FSInputFile, InputMediaPhoto
from config import MEDIA_FOLDER
from utils.storage import USER_CONTEXT

router = Router()

VALID_EXT = (".jpg", ".jpeg", ".png", ".webp", ".gif")


# -------------------------------------------------------
# ТРИГГЕРЫ, ПО КОТОРЫМ ПОЛЬЗОВАТЕЛЬ ПРОСИТ ПРИМЕРЫ
# -------------------------------------------------------

TRIGGERS = [
    "пример", "примеры", "покажи примеры", "скинь примеры",
    "хочу примеры", "можно примеры", "дай примеры",
    "примерчики", "прмиеры",
    "выводы", "покажи выводы", "пример вывода", "скинь выводы",
    "результаты", "покажи результаты", "скинь результаты",
    "операции", "доходы операции", "скинь операции",
    "скрин", "скрины", "скинь скрин",
    "примеры дохода", "покажи заработок",
    "не верю", "сомневаюсь", "пруф", "пруфы",
    "доказательства", "доказательство", "докажи"
]


@router.message(F.text.lower().in_(TRIGGERS))
async def user_asks_examples(message: Message):
    await send_examples_grouped(message)


# -------------------------------------------------------
#   ПОМОЩНИК — ОТПРАВИТЬ АЛЬБОМ С КОММЕНТАРИЕМ
# -------------------------------------------------------

async def send_album(message: Message, files: list, caption: str | None = None):
    """
    Отправляет фото группами по 10.
    В первом фото — подпись.
    """
    if not files:
        return

    batch = []

    for idx, file_path in enumerate(files):
        if idx == 0 and caption:
            media = InputMediaPhoto(
                media=FSInputFile(file_path),
                caption=caption,
                parse_mode="HTML"
            )
        else:
            media = InputMediaPhoto(
                media=FSInputFile(file_path)
            )

        batch.append(media)

        if len(batch) == 10:
            await message.answer_media_group(batch)
            batch = []

    # отправить остаток
    if batch:
        await message.answer_media_group(batch)


# -------------------------------------------------------
#   ГЛАВНАЯ ФУНКЦИЯ — ОТПРАВИТЬ ПРИМЕРЫ
# -------------------------------------------------------

async def send_examples_grouped(message: Message):
    user_id = message.from_user.id

    # Проверка — отправляли ли ранее
    if USER_CONTEXT.get(user_id, {}).get("examples_sent", False):
        await message.answer(
            "Я уже отправляла вам примеры 🌿\n"
            "Если хотите — могу продублировать 💛"
        )
        return

    folder_black = os.path.join(MEDIA_FOLDER, "black")  # поступления на Bybit
    folder_blue = os.path.join(MEDIA_FOLDER, "blue")    # выводы с платформы

    os.makedirs(folder_black, exist_ok=True)
    os.makedirs(folder_blue, exist_ok=True)

    black_files = [
        os.path.join(folder_black, f) for f in os.listdir(folder_black)
        if f.lower().endswith(VALID_EXT)
    ]
    blue_files = [
        os.path.join(folder_blue, f) for f in os.listdir(folder_blue)
        if f.lower().endswith(VALID_EXT)
    ]

    if not black_files and not blue_files:
        await message.answer("Пока нет загруженных примеров 😊")
        return

    await message.answer("Хорошо, отправляю примеры 🌿")

    # 1) Bybit входящие (черный фон)
    if black_files:
        await send_album(
            message,
            black_files,
            caption=(
                "🌙 <b>Поступления денег на биржу Bybit</b>\n"
                "Это входящие транзакции — когда средства доходят на аккаунт."
            )
        )

    # 2) Выводы с платформы (синий фон)
    if blue_files:
        await send_album(
            message,
            blue_files,
            caption=(
                "💎 <b>Выводы с платформы</b>\n"
                "Это транзакции, которые вы отправляете на свой кошелёк."
            )
        )

    USER_CONTEXT[user_id]["examples_sent"] = True


# -------------------------------------------------------
#   ПРОВЕРКА — ЗАПРАШИВАЕТ ЛИ ДАША ПРИМЕРЫ АВТОМАТИЧЕСКИ
# -------------------------------------------------------

def dashas_reply_requests_examples(ai_reply: str) -> bool:
    text = ai_reply.lower()

    triggers = [
        "могу показать примеры",
        "могу отправить примеры",
        "могу скинуть примеры",
        "хочешь покажу примеры",
        "могу отправить выводы",
        "могу показать выводы",
        "могу показать операции",
        "если хочешь — покажу",
        'ниже прикрепил примеры выводов'
        'прикрепил', 'примеры', 'выводов', 'выводы'

    ]

    return any(t in text for t in triggers)
