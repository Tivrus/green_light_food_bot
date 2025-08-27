#!/usr/bin/env python3
"""
Главный файл для запуска Telegram бота с поддержкой браузеров
"""

import sys
import os
import asyncio
import logging
import signal
from typing import Optional

# Добавляем путь к проекту
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Импорты из проекта
from imports.__imports__ import *
from core.bot import main, set_browser_manager
from core.config import LOG_LEVEL, LOG_FORMAT
from browser.browser_manager import BrowserManager

# Глобальная переменная для менеджера браузеров
browser_manager: Optional[BrowserManager] = None

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def signal_handler(signum, frame):
    """Обработчик сигналов для корректного завершения"""
    logger.info(f"Получен сигнал {signum}, завершение работы...")
    
    global browser_manager
    if browser_manager:
        logger.info("Закрытие браузеров...")
        browser_manager.close_all_browsers()
    
    sys.exit(0)

async def initialize_browsers(num_browsers: int = 1) -> bool:
    """Инициализация браузеров"""
    global browser_manager
    
    try:
        logger.info(f"Инициализация {num_browsers} браузеров...")
        
        # Создание менеджера браузеров
        browser_manager = BrowserManager()
        
        # Запуск браузеров
        success = browser_manager.start_browsers(num_browsers)
        
        if success:
            logger.info("Браузеры успешно инициализированы")
            
            # Передаем менеджер браузеров в модуль bot
            set_browser_manager(browser_manager)
            logger.info("Менеджер браузеров передан в модуль bot")
            
            # Проверяем статус браузеров
            ready_count = sum(1 for status in browser_manager.browser_status.values() if status['ready'])
            total_browsers = len(browser_manager.browser_status)
            
            logger.info(f"Готово к работе: {ready_count}/{total_browsers} браузеров")
            
            if ready_count > 0:
                logger.info("Браузеры готовы к работе")
                return True
            else:
                logger.error("Ни один браузер не готов к работе")
                return False
        else:
            logger.error("Не удалось запустить браузеры")
            return False
            
    except Exception as e:
        logger.error(f"Ошибка инициализации браузеров: {e}")
        return False

async def run_bot_with_browsers():
    """Запуск бота с браузерами"""
    global browser_manager
    
    try:
        logger.info("🚀 Запуск Telegram бота с браузерами...")
        
        # Регистрируем обработчики сигналов
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Инициализация браузеров
        browsers_success = await initialize_browsers(2)  # Запускаем 2 браузера для работы
        
        if browsers_success:
            logger.info("✅ Браузеры успешно запущены")
            
            # Проверяем готовность браузеров
            if browser_manager and browser_manager.is_ready():
                logger.info(f"📊 Количество активных браузеров: {len(browser_manager.get_all_browsers())}")
                
                # Запуск бота
                logger.info("🤖 Запуск Telegram бота...")
                await main()
            else:
                logger.warning("⚠️ Браузеры не готовы, запускаем бота без браузеров")
                await main()
        else:
            logger.error("❌ Не удалось запустить браузеры")
            logger.info("🤖 Запускаем бота без браузеров...")
            await main()
            
    except KeyboardInterrupt:
        logger.info("🛑 Бот остановлен пользователем")
        cleanup_browsers()
        
    except Exception as e:
        logger.error(f"❌ Ошибка при запуске бота: {e}")
        cleanup_browsers()
        raise



def cleanup_browsers():
    """Очистка браузеров при завершении"""
    global browser_manager
    
    if browser_manager:
        try:
            logger.info("🔄 Закрытие браузеров...")
            browser_manager.close_all_browsers()
            logger.info("✅ Браузеры закрыты")
        except Exception as e:
            logger.error(f"❌ Ошибка закрытия браузеров: {e}")

def get_browser_manager() -> Optional[BrowserManager]:
    """Получение глобального менеджера браузеров"""
    from core.bot import get_browser_manager as bot_get_manager
    manager = bot_get_manager()
    logger.info(f"Запрос менеджера браузеров: {manager}")
    return manager

if __name__ == "__main__":
    # Запуск основного приложения
    asyncio.run(run_bot_with_browsers())
