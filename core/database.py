import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from imports.__imports__ import *

class Database:
    def __init__(self):
        self.db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "db", "database.json")
        self.ensure_db_exists()
    
    def ensure_db_exists(self):
        """Создает файл базы данных если он не существует"""
        if not os.path.exists(self.db_path):
            initial_data = {
                "users": [],
                "statistics": {
                    "total_photos": 0,
                    "total_users": 0,
                    "last_updated": None
                }
            }
            self.save_data(initial_data)
    
    def load_data(self):
        """Загружает данные из JSON файла"""
        try:
            with open(self.db_path, 'r', encoding='utf-8') as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            # Если файл поврежден или не существует, создаем новый
            self.ensure_db_exists()
            return self.load_data()
    
    def save_data(self, data):
        """Сохраняет данные в JSON файл"""
        try:
            with open(self.db_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
        except Exception as e:
            logging.error(f"Ошибка при сохранении данных: {e}")
    
    def add_user(self, user_id, user_name):
        """Добавляет нового пользователя в базу данных"""
        data = self.load_data()
        
        # Проверяем, существует ли пользователь
        for user in data["users"]:
            if user["user_id"] == user_id:
                # Обновляем имя если изменилось
                if user["name"] != user_name:
                    user["name"] = user_name
                    self.save_data(data)
                    logging.info(f"Обновлено имя пользователя {user_id}: {user_name}")
                return
        
        # Создаем новую запись о пользователе
        user_record = {
            "user_id": user_id,
            "name": user_name,
            "photos": []
        }
        
        data["users"].append(user_record)
        data["statistics"]["total_users"] += 1
        data["statistics"]["last_updated"] = datetime.now().isoformat()
        
        # Сохраняем данные
        self.save_data(data)
        
        logging.info(f"Добавлен новый пользователь: {user_id} ({user_name})")

    def add_photo_record(self, user_id, user_name, photo_filename, nutrition_data=None):
        """Добавляет запись о новой фотографии с данными о питании"""
        # Сначала добавляем пользователя (если его нет)
        self.add_user(user_id, user_name)
        
        data = self.load_data()
        
        # Добавляем запись о фотографии
        photo_record = {
            "filename": photo_filename,
            "datetime": datetime.now().isoformat(),
            "timestamp": time.time(),
            "nutrition": nutrition_data or {
                "calories": 0,
                "proteins": 0,
                "fats": 0,
                "carbs": 0,
                "food_items": []
            }
        }
        
        # Находим пользователя и добавляем фото
        for user in data["users"]:
            if user["user_id"] == user_id:
                user["photos"].append(photo_record)
                break
        
        # Обновляем статистику
        data["statistics"]["total_photos"] += 1
        data["statistics"]["last_updated"] = datetime.now().isoformat()
        
        # Сохраняем данные
        self.save_data(data)
        
        logging.info(f"Добавлена запись: пользователь {user_id} ({user_name}) отправил фото {photo_filename}")
    
    def get_user_stats(self, user_id):
        """Получает статистику пользователя"""
        data = self.load_data()
        for user in data["users"]:
            if user["user_id"] == user_id:
                return {
                    "user_id": user["user_id"],
                    "name": user["name"],
                    "photos_count": len(user["photos"]),
                    "photos": user["photos"]
                }
        return None
    
    def get_daily_report(self, user_id, date_str=None):
        """Получает ежедневный отчет пользователя"""
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
        
        data = self.load_data()
        for user in data["users"]:
            if user["user_id"] == user_id:
                daily_photos = []
                total_calories = 0
                total_proteins = 0
                total_fats = 0
                total_carbs = 0
                
                for photo in user["photos"]:
                    photo_date = datetime.fromisoformat(photo["datetime"]).strftime("%Y-%m-%d")
                    if photo_date == date_str:
                        daily_photos.append(photo)
                        nutrition = photo.get("nutrition", {})
                        total_calories += nutrition.get("calories", 0)
                        total_proteins += nutrition.get("proteins", 0)
                        total_fats += nutrition.get("fats", 0)
                        total_carbs += nutrition.get("carbs", 0)
                
                return {
                    "date": date_str,
                    "photos": daily_photos,
                    "total_calories": total_calories,
                    "total_proteins": total_proteins,
                    "total_fats": total_fats,
                    "total_carbs": total_carbs
                }
        return None
    
    def get_total_stats(self):
        """Получает общую статистику"""
        data = self.load_data()
        return data["statistics"]
    
    def get_all_users(self):
        """Получает всех пользователей"""
        data = self.load_data()
        return data["users"]
    
    def get_users_with_photos_today(self):
        """Получает пользователей, которые отправляли фото сегодня"""
        today = datetime.now().strftime("%Y-%m-%d")
        data = self.load_data()
        users_with_photos = []
        
        for user in data["users"]:
            for photo in user["photos"]:
                photo_date = datetime.fromisoformat(photo["datetime"]).strftime("%Y-%m-%d")
                if photo_date == today:
                    users_with_photos.append(user)
                    break
        
        return users_with_photos

    def get_users_without_photos(self):
        """Получает пользователей, которые не отправляли фотографии"""
        data = self.load_data()
        users_without_photos = []
        
        for user in data["users"]:
            if len(user["photos"]) == 0:
                users_without_photos.append(user)
        
        return users_without_photos

    def get_users_with_photos(self):
        """Получает пользователей, которые отправляли фотографии"""
        data = self.load_data()
        users_with_photos = []
        
        for user in data["users"]:
            if len(user["photos"]) > 0:
                users_with_photos.append(user)
        
        return users_with_photos

# Создаем глобальный экземпляр базы данных
db = Database()
