import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from imports.__imports__ import *

# Определяем путь к .env файлу
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")

# Загружаем переменные окружения из .env файла
if os.path.exists(ENV_PATH):
    load_dotenv(ENV_PATH)
else:
    logging.warning(f".env файл не найден: {ENV_PATH}")

# Конфигурация бота
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Список администраторов (ID пользователей)
ADMIN_IDS = []
admin_ids_str = os.getenv("ADMIN_IDS", "")
if admin_ids_str:
    try:
        ADMIN_IDS = [int(id.strip()) for id in admin_ids_str.split(",") if id.strip()]
    except ValueError as e:
        logging.error(f"Ошибка при парсинге ADMIN_IDS из .env файла: {e}")

# Пути к папкам
IMGS_DIR = os.path.join(BASE_DIR, "db", "imgs")

# Настройки логирования
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Проверяем наличие токена
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в переменных окружения. Создайте файл .env с BOT_TOKEN=your_token")

def is_admin(user_id):
    """Проверяет, является ли пользователь администратором"""
    return user_id in ADMIN_IDS
