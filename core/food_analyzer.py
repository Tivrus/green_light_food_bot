"""
Анализатор еды для сохранения данных о проанализированных блюдах
"""
import json
import os
from datetime import datetime
from typing import Dict, Any, List

class FoodAnalyzer:
    def __init__(self, db_path: str = "db/food_data.json"):
        self.db_path = db_path
        self._ensure_db_exists()
    
    def _ensure_db_exists(self):
        """Создает файл базы данных если не существует"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        if not os.path.exists(self.db_path):
            self._save_data({"food_entries": [], "daily_reports": {}})
    
    def save_food_analysis(self, image_path: str, analysis_data: Dict[str, Any]) -> bool:
        """Сохраняет анализ еды в базу данных"""
        try:
            data = self._load_data()
            
            # Создаем запись о еде
            food_entry = {
                "id": self._generate_id(),
                "timestamp": datetime.now().isoformat(),
                "image_path": image_path,
                "analysis": analysis_data,
                "is_food": analysis_data.get("is_food", True),
                "total_calories": self._get_total_calories(analysis_data),
                "total_proteins": self._get_total_nutrients(analysis_data, "proteins"),
                "total_fats": self._get_total_nutrients(analysis_data, "fats"),
                "total_carbs": self._get_total_nutrients(analysis_data, "carbs")
            }
            
            data["food_entries"].append(food_entry)
            
            # Обновляем ежедневный отчет
            self._update_daily_report(data, food_entry)
            
            self._save_data(data)
            print(f"✅ Анализ еды сохранен: {food_entry['id']}")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка сохранения анализа еды: {e}")
            return False
    
    def _generate_id(self) -> str:
        """Генерирует уникальный ID для записи"""
        return f"food_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    def _get_total_calories(self, analysis_data: Dict[str, Any]) -> float:
        """Извлекает общую калорийность из данных анализа"""
        try:
            if "json_data" in analysis_data and analysis_data["json_data"]:
                summary = analysis_data["json_data"].get("summary", {})
                # Используем правильные ключи из JSON ответа ИИ
                return float(summary.get("total_calories_kcal", summary.get("calories", 0)))
            return 0.0
        except:
            return 0.0
    
    def _get_total_nutrients(self, analysis_data: Dict[str, Any], nutrient: str) -> float:
        """Извлекает общее количество нутриентов из данных анализа"""
        try:
            if "json_data" in analysis_data and analysis_data["json_data"]:
                summary = analysis_data["json_data"].get("summary", {})
                # Используем правильные ключи из JSON ответа ИИ
                nutrient_key = f"total_{nutrient}_g"
                return float(summary.get(nutrient_key, summary.get(nutrient, 0)))
            return 0.0
        except:
            return 0.0
    
    def _update_daily_report(self, data: Dict[str, Any], food_entry: Dict[str, Any]):
        """Обновляет ежедневный отчет"""
        date_key = datetime.now().strftime("%Y-%m-%d")
        
        if date_key not in data["daily_reports"]:
            data["daily_reports"][date_key] = {
                "total_calories": 0,
                "total_proteins": 0,
                "total_fats": 0,
                "total_carbs": 0,
                "food_count": 0,
                "foods": []
            }
        
        daily = data["daily_reports"][date_key]
        daily["total_calories"] += food_entry["total_calories"]
        daily["total_proteins"] += food_entry["total_proteins"]
        daily["total_fats"] += food_entry["total_fats"]
        daily["total_carbs"] += food_entry["total_carbs"]
        daily["food_count"] += 1
        daily["foods"].append({
            "id": food_entry["id"],
            "image_path": food_entry["image_path"],
            "calories": food_entry["total_calories"],
            "timestamp": food_entry["timestamp"]
        })
    
    def get_daily_report(self, date: str = None) -> Dict[str, Any]:
        """Получает ежедневный отчет"""
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        
        data = self._load_data()
        return data["daily_reports"].get(date, {
            "total_calories": 0,
            "total_proteins": 0,
            "total_fats": 0,
            "total_carbs": 0,
            "food_count": 0,
            "foods": []
        })
    
    def get_all_food_entries(self) -> List[Dict[str, Any]]:
        """Получает все записи о еде"""
        data = self._load_data()
        return data.get("food_entries", [])
    
    def _load_data(self) -> Dict[str, Any]:
        """Загружает данные из файла"""
        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"food_entries": [], "daily_reports": {}}
    
    def _save_data(self, data: Dict[str, Any]):
        """Сохраняет данные в файл"""
        with open(self.db_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
