import os
from dotenv import load_dotenv

load_dotenv()

# Telegram bot token
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# Groq API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# ID менеджера, куда бот будет пересылать заявки
MANAGER_CHAT_ID = os.getenv("MANAGER_CHAT_ID", "")

# Путь к файлу хранения пользователей
USER_STORAGE_PATH = "storage/users.json"

# Папка с медиафайлами
MEDIA_FOLDER = "storage/media"
ALL_USERS_CHAT_ID = -1003266309358      # группа для всех
HOT_USERS_CHAT_ID = -1003279899692      # группа для прогретых
