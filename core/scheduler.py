import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from imports.__imports__ import *
from .config import BOT_TOKEN
from .daily_reports import send_daily_reports
from browser import BrowserManager

# Глобальный менеджер браузеров
browser_manager = None

async def start_browsers_task(num_browsers: int = 2):
    """Задача для запуска браузеров"""
    global browser_manager
    try:
        logging.info(f"Запуск {num_browsers} браузеров...")
        browser_manager = BrowserManager()
        success = browser_manager.start_browsers(num_browsers)
        
        if success:
            logging.info(f"Браузеры успешно запущены: {num_browsers} штук")
            return True
        else:
            logging.error("Ошибка запуска браузеров")
            return False
    except Exception as e:
        logging.error(f"Ошибка при запуске браузеров: {e}")
        return False

async def send_daily_reports_task():
    """Задача для отправки ежедневных отчетов"""
    try:
        bot = Bot(token=BOT_TOKEN)
        sent_count = await send_daily_reports(bot)
        await bot.session.close()
        logging.info(f"Автоматическая отправка отчетов завершена. Отправлено: {sent_count}")
        return sent_count
    except Exception as e:
        logging.error(f"Ошибка при автоматической отправке отчетов: {e}")
        return 0

async def schedule_daily_reports():
    """Планировщик для ежедневной отправки отчетов"""
    while True:
        try:
            # Получаем текущее время
            now = datetime.now()
            
            # Отправляем отчеты в 21:00 каждый день
            if now.hour == 21 and now.minute == 0:
                logging.info("Запуск автоматической отправки ежедневных отчетов...")
                await send_daily_reports_task()
                # Ждем 1 минуту чтобы не отправлять несколько раз
                await asyncio.sleep(60)
            else:
                # Проверяем каждую минуту
                await asyncio.sleep(60)
                
        except Exception as e:
            logging.error(f"Ошибка в планировщике отчетов: {e}")
            await asyncio.sleep(60)

def get_browser_manager():
    """Получение глобального менеджера браузеров"""
    return browser_manager

if __name__ == "__main__":
    # Запуск планировщика
    asyncio.run(schedule_daily_reports())
