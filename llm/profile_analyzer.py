import asyncio
import json
from groq import Groq

from config import GROQ_API_KEY
from llm.profile_prompt import PROFILE_ANALYZER_PROMPT

# Модель анализа профиля
PROFILE_MODEL = "openai/gpt-oss-120b"

client = Groq(api_key=GROQ_API_KEY)


# =====================================
#  УТИЛИТА: извлечь JSON из мусора
# =====================================
def safe_load_json(text: str) -> dict:
    try:
        return json.loads(text)
    except:
        try:
            cleaned = text[text.find("{"): text.rfind("}") + 1]
            return json.loads(cleaned)
        except:
            return {}


# =====================================
#  УТИЛИТА: нормализация выходных данных
# =====================================
def normalize_profile(profile: dict) -> dict:
    return {
        "interest_probability": profile.get("interest_probability", 0.0),
        "state": profile.get("state", "warming"),
        "tone": profile.get("tone", "neutral"),
        "trust_level": profile.get("trust_level", 0.0),
        "name": profile.get("name"),
        "age": profile.get("age"),
        "city": profile.get("city"),
        "free_time": profile.get("free_time"),
        "interest": profile.get("interest"),
        "reason": profile.get("reason", "")
    }


# =====================================
#  ГЛАВНАЯ ФУНКЦИЯ АНАЛИЗА
# =====================================
async def analyze_profile(history: list) -> dict:
    """
    Анализирует историю диалога и возвращает расширенный JSON-профиль.
    """

    messages = [{"role": "system", "content": PROFILE_ANALYZER_PROMPT}]

    for h in history:
        messages.append({
            "role": h.get("role", "user"),
            "content": h.get("content", "")
        })

    try:
        # Выполняем LLM-вызов в отдельном потоке
        response = await asyncio.to_thread(
            client.chat.completions.create,
            model=PROFILE_MODEL,
            messages=messages,
            temperature=0.1,
            max_tokens=300,
        )

        raw = response.choices[0].message.content
        parsed = safe_load_json(raw)

        return normalize_profile(parsed)

    except Exception as e:
        print(f"[PROFILE_ANALYZER ERROR] {e}")

        return {
            "interest_probability": 0.0,
            "state": "warming",
            "tone": "neutral",
            "trust_level": 0.0,
            "name": None,
            "age": None,
            "city": None,
            "free_time": None,
            "interest": None,
            "reason": "fallback after error"
        }
