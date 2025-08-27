import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from imports.__imports__ import *
from .database import db

class DailyReports:
    def __init__(self, bot):
        self.bot = bot
    
    def format_daily_report(self, report_data):
        """Форматирует ежедневный отчет"""
        if not report_data or not report_data["photos"]:
            return None
        
        # Форматируем дату
        date_obj = datetime.strptime(report_data["date"], "%Y-%m-%d")
        formatted_date = date_obj.strftime("%d-%m-%Y")
        
        # Начинаем формировать отчет
        report = f"📄 Отчет за {formatted_date}\n\n"
        report += "🍽 Приемы пищи:\n"
        
        # Добавляем каждый прием пищи
        for i, photo in enumerate(report_data["photos"], 1):
            nutrition = photo.get("nutrition", {})
            food_items = nutrition.get("food_items", ["еда"])
            calories = nutrition.get("calories", 0)
            
            # Форматируем время
            photo_time = datetime.fromisoformat(photo["datetime"]).strftime("%H:%M")
            
            # Формируем список продуктов
            food_list = ", ".join(food_items) if food_items else "еда"
            
            report += f" {i}. {food_list}, {calories} ккал ({photo_time})\n"
        
        # Добавляем итоги
        report += "\n📊 Итого за день:\n"
        report += f"⚡️ Калорий: {report_data['total_calories']} ккал\n"
        report += f"🥩 Белков: {report_data['total_proteins']} г\n"
        report += f"🧈 Жиров: {report_data['total_fats']} г\n"
        report += f"🍞 Углеводов: {report_data['total_carbs']} г"
        
        return report
    
    async def send_daily_report_to_user(self, user_id, report_data):
        """Отправляет ежедневный отчет пользователю"""
        try:
            report_text = self.format_daily_report(report_data)
            if report_text:
                await self.bot.send_message(
                    chat_id=user_id,
                    text=report_text
                )
                logging.info(f"Отправлен ежедневный отчет пользователю {user_id}")
                return True
            else:
                logging.info(f"Нет данных для отчета пользователю {user_id}")
                return False
        except Exception as e:
            logging.error(f"Ошибка при отправке отчета пользователю {user_id}: {e}")
            return False
    
    async def send_daily_reports_to_all_users(self):
        """Отправляет ежедневные отчеты всем пользователям, которые отправляли фото сегодня"""
        users_with_photos = db.get_users_with_photos_today()
        sent_count = 0
        
        for user in users_with_photos:
            user_id = user["user_id"]
            report_data = db.get_daily_report(user_id)
            
            if await self.send_daily_report_to_user(user_id, report_data):
                sent_count += 1
        
        logging.info(f"Отправлено {sent_count} ежедневных отчетов из {len(users_with_photos)} пользователей")
        return sent_count

# Функция для запуска отправки отчетов (будет вызываться по расписанию)
async def send_daily_reports(bot):
    """Функция для отправки ежедневных отчетов"""
    reports = DailyReports(bot)
    return await reports.send_daily_reports_to_all_users()
