import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from imports.__imports__ import *
from .config import BOT_TOKEN, IMGS_DIR, LOG_LEVEL, LOG_FORMAT, is_admin, ADMIN_IDS
from .database import db
from .daily_reports import DailyReports
from .admin_panel import handle_admin_command, handle_admin_callback

# Настройка логирования
logging.basicConfig(level=getattr(logging, LOG_LEVEL), format=LOG_FORMAT)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Создаем папку для изображений если её нет
os.makedirs(IMGS_DIR, exist_ok=True)

# Глобальные переменные для управления анимацией
animation_running = False
animation_task = None
current_loading_message = None

# Глобальная переменная для менеджера браузеров
browser_manager = None

def set_browser_manager(manager):
    """Устанавливает глобальный менеджер браузеров"""
    global browser_manager
    browser_manager = manager
    logging.info(f"Менеджер браузеров установлен: {manager}")

def get_browser_manager():
    """Получает глобальный менеджер браузеров"""
    global browser_manager
    return browser_manager

async def stop_animation_with_text(ai_response_text):
    """Функция для остановки анимации и замены текстом от ИИ"""
    global animation_running, current_loading_message
    
    logging.info(f"Останавливаем анимацию и отправляем ответ: {ai_response_text}")
    
    # Останавливаем анимацию
    animation_running = False
    
    # Ждем завершения анимации
    if animation_task:
        try:
            await asyncio.wait_for(animation_task, timeout=1.0)
        except asyncio.TimeoutError:
            pass
    
    # Заменяем сообщение на ответ от ИИ
    if current_loading_message:
        try:
            logging.info(f"Обновляем сообщение {current_loading_message.message_id} в чате {current_loading_message.chat.id}")
            await bot.edit_message_text(
                chat_id=current_loading_message.chat.id,
                message_id=current_loading_message.message_id,
                text=ai_response_text
            )
            logging.info("Сообщение успешно обновлено")
        except Exception as e:
            logging.warning(f"Ошибка при обновлении сообщения ИИ: {e}")
            # Отправляем новое сообщение если не удалось обновить
            logging.info("Отправляем новое сообщение вместо обновления")
            await current_loading_message.answer(ai_response_text)
    else:
        logging.warning("current_loading_message не найден")

async def run_animation(chat_id, message_id):
    """Функция для запуска анимации загрузки"""
    global animation_running
    
    spinner_frames = [
        '⠉','⠈','⠘','⠐','⠰','⠠','⠤','⠄','⠆','⠂','⠃','⠁']
    word = 'Обработка может занять некоторое время, пожалуйста, подождите'
    frame_index = 0
    
    # Анимация до остановки
    while animation_running:
        try:
            current_frame = word + ' ' +spinner_frames[frame_index]
            await bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=current_frame
            )
            await asyncio.sleep(0.15)  
            
            # Переходим к следующему кадру
            frame_index = (frame_index + 1) % len(spinner_frames)
            
        except Exception as e:
            logging.warning(f"Ошибка при обновлении анимации: {e}")
            await asyncio.sleep(0.15)
            continue

@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    # Добавляем пользователя в базу данных
    user_id = message.from_user.id
    user_name = message.from_user.first_name or message.from_user.username or "Неизвестный"
    db.add_user(user_id, user_name)
    
    welcome_text = """Ты только что получил доступ к уникальному БОТУ.

🚀Я-РЕВОЛЮЦИЯ В МИРЕ ПОХУДЕНИЯ.🚀

Как это устроено?
📸 Ты ешь как обычно, но теперь просто фотографируешь еду — я мгновенно считаю калории.🔥

Давай попробуем?🤔 

Просто ОТПРАВЬ ЛЮБУЮ ФОТОГРАФИЮ,👇👇👇👇👇
на которой изображена еда или загрузи из Интернета, чтобы проверить как это работает🚀


ПРИКРЕПИТЕ ФОТОГРАФИЮ📎👇📸"""
    
    await message.answer(welcome_text)

@dp.message(Command("report"))
async def cmd_report(message: Message):
    """Обработчик команды /report - показывает ежедневный отчет"""
    user_id = message.from_user.id
    user_name = message.from_user.first_name or message.from_user.username or "Неизвестный"
    
    # Добавляем пользователя в базу данных (если его нет)
    db.add_user(user_id, user_name)
    
    # Получаем ежедневный отчет
    report_data = db.get_daily_report(user_id)
    
    if report_data and report_data["photos"]:
        # Форматируем отчет
        reports = DailyReports(bot)
        report_text = reports.format_daily_report(report_data)
        await message.answer(report_text)
    else:
        await message.answer("📄 У вас пока нет приемов пищи за сегодня. Отправьте фото еды, чтобы начать отслеживание!")

@dp.message(Command("admin"))
async def cmd_admin(message: Message):
    """Обработчик команды /admin"""
    await handle_admin_command(message, bot)

@dp.callback_query()
async def handle_callback(callback: CallbackQuery):
    """Обработчик callback'ов"""
    if callback.data.startswith("admin_"):
        await handle_admin_callback(callback, bot)

@dp.message()
async def handle_photo(message: Message):
    """Обработчик фотографий"""
    global animation_running, animation_task, current_loading_message
    
    if message.photo:
        logging.info("Получена фотография для анализа")
        
        # Проверяем доступность менеджера браузеров заранее
        try:
            manager = get_browser_manager()
            logging.info(f"Глобальный менеджер браузеров: {manager}")
            if manager:
                logging.info(f"Статус браузеров: {manager.is_ready()}")
                logging.info(f"Количество браузеров: {len(manager.browsers)}")
            else:
                logging.warning("Менеджер браузеров не найден")
        except Exception as e:
            logging.error(f"Ошибка проверки менеджера браузеров: {e}")
        
        # Получаем информацию о пользователе
        # Получаем информацию о пользователе
        user_id = message.from_user.id
        user_name = message.from_user.first_name or message.from_user.username or "Неизвестный"
        current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Отправляем сообщение с анимацией загрузки
        current_loading_message = await message.answer("📸 Анализирую фотографию...")
        
        # Запускаем анимацию
        animation_running = True
        animation_task = asyncio.create_task(
            run_animation(message.chat.id, current_loading_message.message_id)
        )
        
        # Получаем файл с максимальным разрешением
        photo = message.photo[-1]
        file_info = await bot.get_file(photo.file_id)
        
        # Создаем имя файла: user_id_date_time.extension
        file_extension = file_info.file_path.split('.')[-1] if '.' in file_info.file_path else 'jpg'
        filename = f"{user_id}_{current_time}.{file_extension}"
        file_path = os.path.join(IMGS_DIR, filename)
        
        # Скачиваем файл
        await bot.download_file(file_info.file_path, file_path)
        
        # Анализируем еду через ИИ используя уже запущенные браузеры
        try:
            # Получаем глобальный менеджер браузеров из модуля bot
            manager = get_browser_manager()

            def analyze_sync() -> Dict[str, Any]:
                # Проверяем доступность глобального менеджера браузеров
                if not manager:
                    logging.error("Менеджер браузеров не найден")
                    return {"error": "browser_manager_not_initialized"}
                
                logging.info(f"Менеджер браузеров найден: {manager}")
                logging.info(f"Статус готовности: {manager.is_ready()}")
                logging.info(f"Количество браузеров: {len(manager.browsers)}")
                
                if not manager.is_ready():
                    logging.error("Браузеры не готовы к работе")
                    return {"error": "browsers_not_ready"}
                
                # Получаем доступный браузер для обработки задачи
                target_id = manager.get_available_browser()
                logging.info(f"Доступный браузер: {target_id}")
                
                if target_id is None:
                    logging.warning("Нет доступных браузеров, пытаемся перезапустить")
                    # Пытаемся перезапустить неработающие браузеры
                    if manager.restart_failed_browsers():
                        target_id = manager.get_available_browser()
                    
                    if target_id is None:
                        logging.error("Не удалось получить доступный браузер после перезапуска")
                        return {"error": "no_available_browsers"}
                
                logging.info(f"Используем браузер {target_id} для анализа изображения")
                
                return manager.analyze_food_with_prompt(target_id, file_path)

            result = await asyncio.to_thread(analyze_sync)
            
            logging.info(f"Результат анализа: {result}")
            
            if "error" in result:
                error_msg = result['error']
                logging.error(f"Ошибка анализа: {error_msg}")
                if error_msg == "browser_manager_not_initialized":
                    ai_response = "❌ Система браузеров не инициализирована. Попробуйте позже."
                elif error_msg == "browsers_not_ready":
                    ai_response = "❌ Браузеры не готовы к работе. Попробуйте позже."
                elif error_msg == "no_available_browsers":
                    ai_response = "❌ Нет доступных браузеров. Попробуйте позже."
                else:
                    ai_response = f"❌ Ошибка анализа: {error_msg}"
            else:
                # Используем форматированный ответ от ИИ
                ai_response = result.get("formatted_text", "Анализ завершен, но формат ответа не найден")
                logging.info(f"Ответ ИИ: {ai_response}")
                
                # Сохраняем данные в базу если это еда
                if result.get("is_food", False):
                    # Извлекаем данные для базы
                    json_data = result.get("json_data", {})
                    if json_data:
                        summary = json_data.get("summary", {})
                        nutrition_data = {
                            "calories": summary.get("calories", 0),
                            "proteins": summary.get("proteins", 0),
                            "fats": summary.get("fats", 0),
                            "carbs": summary.get("carbs", 0),
                            "food_items": []
                        }
                        
                        # Извлекаем названия блюд
                        dishes = json_data.get("dishes", [])
                        for dish in dishes:
                            nutrition_data["food_items"].append(dish.get("name", "Блюдо"))
                        
                        # Сохраняем в базу данных
                        db.add_photo_record(user_id, user_name, filename, nutrition_data)
            
        except Exception as e:
            logging.error(f"Ошибка анализа еды: {e}")
            ai_response = f"❌ Ошибка при анализе изображения: {str(e)}"
        
        # Останавливаем анимацию и заменяем текстом от ИИ
        await stop_animation_with_text(ai_response)
        
        logging.info(f"Фото сохранено: {file_path}")
        
    elif message.text:
        # Если пользователь отправил текст вместо фото
        await message.answer("Пожалуйста, отправьте фотографию еды для анализа калорий 📸")

async def main():
    """Главная функция запуска бота"""
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
