import asyncio
import json
from groq import Groq
from config import GROQ_API_KEY
from llm.system_prompt import ANALYZE_INTENT_SYSTEM_PROMPT

INTENT_MODEL = "openai/gpt-oss-120b"

client = Groq(api_key=GROQ_API_KEY)


# ============================================================
#   АККУРАТНЫЙ JSON-ПАРСЕР, КОТОРЫЙ НЕ ЛОМАЕТСЯ
# ============================================================
def extract_json(text: str) -> dict:
    """
    Аккуратно извлекает JSON, даже если модель добавила лишние слова.
    Возвращает {} при неудаче.
    """

    if not text:
        return {}

    # Пытаемся обычный JSON
    try:
        return json.loads(text)
    except Exception:
        pass

    # Ищем JSON через { }
    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end != -1:
            cleaned = text[start:end]
            return json.loads(cleaned)
    except Exception:
        pass

    return {}


# ============================================================
#   НОРМАЛИЗАЦИЯ ОТВЕТА
# ============================================================
def normalize(data: dict) -> dict:
    return {
        "state": data.get("state", "warming"),
        "name": data.get("name"),
        "age": data.get("age"),
        "free_time": data.get("free_time"),
        "interest": data.get("interest"),
        "reason": data.get("reason", "")
    }


# ============================================================
#       ОСНОВНАЯ ФУНКЦИЯ АНАЛИЗА
# ============================================================
async def analyze_intent(history: list) -> dict:
    """
    Истинный интеллект маркетинговой воронки.
    Анализирует намерения на основе всей истории диалога.
    """

    messages = [
        {"role": "system", "content": ANALYZE_INTENT_SYSTEM_PROMPT}
    ]

    for h in history:
        messages.append({
            "role": h.get("role", "user"),
            "content": h.get("content", "")
        })

    try:
        response = await asyncio.to_thread(
            client.chat.completions.create,
            model=INTENT_MODEL,
            messages=messages,
            temperature=0.1,
            max_tokens=300,
        )

        raw = response.choices[0].message.content.strip()

        parsed = extract_json(raw)
        result = normalize(parsed)

        return result

    except Exception as e:
        print("Intent analyzer error:", e)

        # Возвращаем безопасный fallback
        return {
            "state": "warming",
            "name": None,
            "age": None,
            "free_time": None,
            "interest": None,
            "reason": "fallback after exception"
        }
