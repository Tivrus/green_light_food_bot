import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from imports.__imports__ import *
from .database import db
from .config import ADMIN_IDS, is_admin

class AdminPanel:
    def __init__(self, bot):
        self.bot = bot
    
    def get_admin_stats(self):
        """Получает общую статистику для админов"""
        data = db.load_data()
        total_stats = data["statistics"]
        users = data["users"]
        
        # Подсчитываем дополнительную статистику
        active_users_today = len(db.get_users_with_photos_today())
        total_photos_today = 0
        
        for user in users:
            for photo in user["photos"]:
                photo_date = datetime.fromisoformat(photo["datetime"]).strftime("%Y-%m-%d")
                if photo_date == datetime.now().strftime("%Y-%m-%d"):
                    total_photos_today += 1
        
        # Дополнительная статистика
        users_with_photos = db.get_users_with_photos()
        users_without_photos = db.get_users_without_photos()
        
        # Топ пользователей по количеству фото
        top_users = sorted(users, key=lambda x: len(x["photos"]), reverse=True)[:5]
        
        return {
            "total_users": total_stats["total_users"],
            "total_photos": total_stats["total_photos"],
            "active_users_today": active_users_today,
            "total_photos_today": total_photos_today,
            "users_with_photos": len(users_with_photos),
            "users_without_photos": len(users_without_photos),
            "top_users": top_users,
            "last_updated": total_stats["last_updated"]
        }
    
    def format_admin_stats(self, stats):
        """Форматирует статистику для админов"""
        report = "🔧 АДМИН ПАНЕЛЬ\n\n"
        report += "📊 Общая статистика:\n"
        report += f"👥 Всего пользователей: {stats['total_users']}\n"
        report += f"📸 Пользователей с фото: {stats['users_with_photos']}\n"
        report += f"👤 Пользователей без фото: {stats['users_without_photos']}\n"
        report += f"📷 Всего фото: {stats['total_photos']}\n"
        report += f"🔥 Активных сегодня: {stats['active_users_today']}\n"
        report += f"📷 Фото сегодня: {stats['total_photos_today']}\n\n"
        
        if stats['last_updated']:
            last_update = datetime.fromisoformat(stats['last_updated']).strftime("%d.%m.%Y %H:%M")
            report += f"🕐 Последнее обновление: {last_update}\n\n"
        
        report += "🏆 Топ пользователей:\n"
        for i, user in enumerate(stats['top_users'], 1):
            report += f"{i}. {user['name']} (ID: {user['user_id']}) - {len(user['photos'])} фото\n"
        
        return report

async def handle_admin_command(message: Message, bot):
    """Обработчик команды /admin"""
    user_id = message.from_user.id
    
    if not is_admin(user_id):
        await message.answer("❌ У вас нет доступа к админ панели")
        return
    
    admin_panel = AdminPanel(bot)
    
    # Создаем клавиатуру для админ панели
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")]
    ])
    
    await message.answer(
        "🔧 Админ панель\n\nВыберите действие:",
        reply_markup=keyboard
    )

async def handle_admin_callback(callback: CallbackQuery, bot):
    """Обработчик callback'ов админ панели"""
    user_id = callback.from_user.id
    
    if not is_admin(user_id):
        await callback.answer("❌ У вас нет доступа к админ панели")
        return
    
    admin_panel = AdminPanel(bot)
    
    if callback.data == "admin_stats":
        stats = admin_panel.get_admin_stats()
        stats_text = admin_panel.format_admin_stats(stats)
        
        # Добавляем кнопку "Назад"
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_back")]
        ])
        
        await callback.message.edit_text(stats_text, reply_markup=keyboard)
    
    elif callback.data == "admin_back":
        # Возвращаемся к главному меню админ панели
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")]
        ])
        
        await callback.message.edit_text(
            "🔧 Админ панель\n\nВыберите действие:",
            reply_markup=keyboard
        )
    
    await callback.answer()
