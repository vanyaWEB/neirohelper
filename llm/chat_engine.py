import asyncio
from groq import Groq
from config import GROQ_API_KEY
from llm.system_prompt import SYSTEM_PROMPT

# Основная модель Даши
LLM_MODEL = "openai/gpt-oss-120b"
# Альтернативы:
# LLM_MODEL = "llama-3.3-70b-instruct"  # умнее, но медленнее


client = Groq(api_key=GROQ_API_KEY)


async def generate_reply(history: list, user_message: str) -> str:
    """
    Генерирует ответ от LLM с учётом:
    - глобального SYSTEM-промпта Даши
    - всей истории диалога
    - нового текста пользователя

    history = [
        {"role": "user", "content": "..."},
        {"role": "assistant", "content": "..."}
    ]
    """

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    # Добавляем историю
    for h in history:
        messages.append({
            "role": h.get("role", "user"),
            "content": h.get("content", "")
        })

    # Новое сообщение пользователя
    messages.append({"role": "user", "content": user_message})

    try:
        # Запрос к модели в отдельном потоке
        response = await asyncio.to_thread(
            client.chat.completions.create,
            model=LLM_MODEL,
            messages=messages,
            temperature=0.55,   # мягкий живой стиль, женственный
            top_p=0.9,
            max_tokens=900,
        )

        reply = response.choices[0].message.content

        # Если пустой ответ (редко, но бывает)
        if not reply or not reply.strip():
            return (
                "Кажется, я чуть задумалась 🌿 "
                "Напишешь ещё раз? Я здесь 💕"
            )

        return reply.strip()

    except Exception as e:
        # Fallback — не роняет воронку
        return (
            "Ой… у меня маленькая техническая заминка 🌿\n"
            "Попробуешь написать снова? 💕"
            f"\n\n(внутренняя ошибка: {e})"
        )

