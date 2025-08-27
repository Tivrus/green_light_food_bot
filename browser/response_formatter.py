"""
Форматтер ответов для преобразования ответа ИИ в нужный формат
"""
import json
import re
from typing import Dict, Any, Optional
from datetime import datetime

class ResponseFormatter:
    def __init__(self):
        self.template = self._get_response_template()
    
    def _get_response_template(self) -> str:
        """Шаблон для форматированного ответа"""
        return """На тарелке изображены следующие ингредиенты:
{dishes_description}

{dishes_details}

📌Общая калорийность и нутриенты:
Калории: {total_calories} ккал
Белки: {total_proteins} г
Жиры: {total_fats} г
Углеводы: {total_carbs} г


{fun_fact}

📉Рекомендации по снижению калорийности:
{recommendations}"""

    def format_ai_response(self, ai_response: str) -> Dict[str, Any]:
        """Форматирует ответ ИИ в нужный формат"""
        try:
            # Пытаемся извлечь JSON из ответа
            json_data = self._extract_json(ai_response)
            print(f"🔍 Извлеченный JSON: {json_data}")
            
            if json_data and "error" in json_data:
                result = {
                    "formatted_text": "На изображении не обнаружена пища.",
                    "json_data": json_data,
                    "is_food": False
                }
                print(f"✅ Результат форматирования (не еда): {result}")
                return result
            
            # Проверяем, что JSON содержит необходимые данные
            if json_data and "dishes" in json_data and "summary" in json_data:
                # Форматируем текстовый ответ
                formatted_text = self._format_text_response(ai_response, json_data)
                print(f"✅ Форматированный текст: {formatted_text[:200]}...")
                
                result = {
                    "formatted_text": formatted_text,
                    "json_data": json_data,
                    "is_food": True
                }
                print(f"✅ Результат форматирования (еда): {result}")
                return result
            else:
                # Если JSON не содержит нужных данных, пытаемся извлечь информацию из текста
                print(f"⚠️ JSON не содержит необходимых данных, пытаемся извлечь из текста")
                formatted_text = self._extract_info_from_text(ai_response)
                result = {
                    "formatted_text": formatted_text,
                    "json_data": json_data,
                    "is_food": True  # Пытаемся обработать как еду
                }
                print(f"✅ Результат форматирования (извлеченный текст): {result}")
                return result
            
        except Exception as e:
            print(f"❌ Ошибка форматирования ответа: {e}")
            # Пытаемся извлечь информацию из текста даже при ошибке
            try:
                formatted_text = self._extract_info_from_text(ai_response)
                result = {
                    "formatted_text": formatted_text,
                    "json_data": None,
                    "is_food": True
                }
            except:
                result = {
                    "formatted_text": ai_response,
                    "json_data": None,
                    "is_food": False
                }
            print(f"✅ Результат форматирования (ошибка): {result}")
            return result
    
    def _extract_json(self, text: str) -> Optional[Dict[str, Any]]:
        """Извлекает JSON из текста ответа с попыткой исправления ошибок"""
        try:
            # Сначала пытаемся найти и исправить JSON
            fixed_json = self._fix_json(text)
            if fixed_json:
                return fixed_json
            
            # Если не удалось исправить, пробуем стандартные методы
            json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
            matches = re.findall(json_pattern, text, re.DOTALL)
            
            for match in matches:
                try:
                    cleaned_match = match.strip()
                    if cleaned_match.startswith('{') and cleaned_match.endswith('}'):
                        return json.loads(cleaned_match)
                except json.JSONDecodeError as e:
                    print(f"❌ Ошибка парсинга JSON: {e}")
                    # Пытаемся исправить этот конкретный match
                    fixed = self._fix_json(match)
                    if fixed:
                        return fixed
                    continue
            
            # Если не нашли по паттерну, попробуем найти вложенный JSON
            if "analysis" in text or "dishes" in text:
                start = text.find('{')
                if start != -1:
                    try:
                        # Ищем закрывающую скобку
                        brace_count = 0
                        end = start
                        for i, char in enumerate(text[start:], start):
                            if char == '{':
                                brace_count += 1
                            elif char == '}':
                                brace_count -= 1
                                if brace_count == 0:
                                    end = i + 1
                                    break
                        
                        if end > start:
                            json_str = text[start:end]
                            return json.loads(json_str)
                    except:
                        pass
            
            return None
        except Exception as e:
            print(f"❌ Ошибка извлечения JSON: {e}")
            return None
    
    def _fix_json(self, text: str) -> Optional[Dict[str, Any]]:
        """Пытается исправить поврежденный JSON"""
        try:
            # Убираем лишние символы в начале и конце
            text = text.strip()
            
            # Если текст не начинается с {, ищем первую {
            if not text.startswith('{'):
                start = text.find('{')
                if start != -1:
                    text = text[start:]
                else:
                    return None
            
            # Если текст не заканчивается на }, пытаемся найти последнюю }
            if not text.endswith('}'):
                # Считаем открывающие и закрывающие скобки
                open_braces = text.count('{')
                close_braces = text.count('}')
                
                # Если не хватает закрывающих скобок, добавляем их
                if open_braces > close_braces:
                    missing_braces = open_braces - close_braces
                    text += '}' * missing_braces
                    print(f"🔧 Добавлено {missing_braces} закрывающих скобок")
            
            # Пытаемся парсить исправленный JSON
            try:
                return json.loads(text)
            except json.JSONDecodeError as e:
                print(f"❌ Не удалось исправить JSON: {e}")
                
                # Дополнительные попытки исправления
                # Убираем лишние запятые в конце объектов
                text = re.sub(r',(\s*[}\]])', r'\1', text)
                
                # Исправляем незакрытые строки
                text = re.sub(r'"([^"]*)$', r'"', text)
                
                # Исправляем незакрытые массивы
                text = re.sub(r'\[([^\]]*)$', r'[\1]', text)
                
                # Исправляем незакрытые объекты
                text = re.sub(r'\{([^}]*)$', r'{\1}', text)
                
                # Убираем лишние запятые перед закрывающими скобками
                text = re.sub(r',\s*([}\]])', r'\1', text)
                
                # Исправляем двойные запятые
                text = re.sub(r',\s*,', r',', text)
                
                # Пытаемся снова
                try:
                    return json.loads(text)
                except:
                    pass
                
                # Последняя попытка - создаем минимальный валидный JSON
                if "error" in text.lower():
                    return {"error": "not_food", "message": "На изображении не обнаружена пища.", "confidence": "high"}
                elif "dishes" in text.lower() or "analysis" in text.lower():
                    # Пытаемся создать базовую структуру
                    try:
                        # Ищем основные поля
                        if '"name"' in text and '"ingredients"' in text:
                            # Это похоже на валидный JSON с блюдами
                            # Добавляем недостающие закрывающие скобки
                            while text.count('{') > text.count('}'):
                                text += '}'
                            while text.count('[') > text.count(']'):
                                text += ']'
                            return json.loads(text)
                    except:
                        pass
                
                return None
                
        except Exception as e:
            print(f"❌ Ошибка исправления JSON: {e}")
            return None
    
    def _extract_info_from_text(self, text: str) -> str:
        """Извлекает информацию из текста, когда JSON не найден"""
        try:
            # Проверяем на известные сообщения об ошибках
            error_messages = [
                "I apologize, but I cannot",
                "I'm sorry, but I",
                "Извините, но я не могу",
                "К сожалению, я не могу"
            ]
            
            for error_msg in error_messages:
                if error_msg in text:
                    return "Извините, произошла ошибка при анализе изображения. Попробуйте отправить фотографию еще раз."
            
            # Если текст содержит JSON, но он не был извлечен корректно
            if "{" in text and "}" in text:
                # Пытаемся найти и извлечь JSON еще раз
                json_data = self._extract_json(text)
                if json_data:
                    return self._format_text_response(text, json_data)
            
            # Пытаемся извлечь информацию из текста
            # Ищем ключевые слова и фразы
            food_keywords = [
                "блюдо", "еда", "пища", "продукт", "ингредиент", "калории", "белки", "жиры", "углеводы",
                "dish", "food", "meal", "ingredient", "calories", "proteins", "fats", "carbs"
            ]
            
            # Проверяем, содержит ли текст информацию о еде
            has_food_info = any(keyword in text.lower() for keyword in food_keywords)
            
            if has_food_info:
                # Пытаемся создать структурированный ответ из текста
                return self._create_structured_response_from_text(text)
            else:
                # Если это просто текст без JSON, создаем простой формат
                lines = text.split('\n')
                formatted_lines = []
                
                for line in lines:
                    line = line.strip()
                    if line:
                        # Убираем лишние пробелы и форматируем
                        if line.startswith('"') and line.endswith('"'):
                            line = line[1:-1]  # Убираем кавычки
                        formatted_lines.append(line)
                
                if formatted_lines:
                    return "\n".join(formatted_lines)
                else:
                    return "Извините, не удалось проанализировать изображение. Попробуйте отправить фотографию еще раз."
                
        except Exception as e:
            print(f"❌ Ошибка извлечения информации из текста: {e}")
            return "Извините, произошла ошибка при анализе изображения. Попробуйте отправить фотографию еще раз."
    
    def _format_text_response(self, ai_response: str, json_data: Optional[Dict]) -> str:
        """Форматирует текстовый ответ в нужный формат"""
        if not json_data:
            # Если JSON не найден, пытаемся извлечь информацию из текста
            return self._extract_info_from_text(ai_response)
        
        # Проверяем, содержит ли JSON нужные данные
        if not json_data.get("dishes") or not json_data.get("summary"):
            print(f"⚠️ JSON не содержит необходимых данных, пытаемся извлечь из текста")
            return self._extract_info_from_text(ai_response)
        
        try:
            # Извлекаем данные из JSON
            dishes = json_data.get("dishes", [])
            summary = json_data.get("summary", {})
            recommendations = json_data.get("recommendations", [])
            fun_fact = json_data.get("fun_fact", "")
            
            # Формируем описание блюд
            dishes_description = self._format_dishes_description(dishes)
            
            # Формируем детали блюд
            dishes_details = self._format_dishes_details(dishes)
            
            # Формируем рекомендации
            recommendations_text = self._format_recommendations(recommendations)
            
            # Подставляем в шаблон
            formatted = self.template.format(
                dishes_description=dishes_description,
                dishes_details=dishes_details,
                total_calories=summary.get("total_calories_kcal", summary.get("calories", 0)),
                total_proteins=summary.get("total_proteins_g", summary.get("proteins", 0)),
                total_fats=summary.get("total_fats_g", summary.get("fats", 0)),
                total_carbs=summary.get("total_carbs_g", summary.get("carbs", 0)),
                fun_fact=fun_fact,
                recommendations=recommendations_text
            )
            
            return formatted
            
        except Exception as e:
            print(f"❌ Ошибка форматирования текста: {e}")
            return ai_response
    
    def _format_dishes_description(self, dishes: list) -> str:
        """Форматирует описание блюд"""
        if not dishes:
            return "Блюда не определены"
        
        descriptions = []
        for i, dish in enumerate(dishes):
            name = dish.get("name", f"Блюдо {i+1}")
            ingredients = dish.get("ingredients", [])
            ingredient_names = [ing.get("name", "") for ing in ingredients if ing.get("name")]
            
            if ingredient_names:
                desc = f"{self._get_dish_emoji(i)} {name} (состоит из {', '.join(ingredient_names)})"
            else:
                desc = f"{self._get_dish_emoji(i)} {name}"
            
            descriptions.append(desc)
        
        return "\n".join(descriptions)
    
    def _format_dishes_details(self, dishes: list) -> str:
        """Форматирует детали блюд с калориями и БЖУ"""
        if not dishes:
            return ""
        
        details = []
        for i, dish in enumerate(dishes):
            name = dish.get("name", f"Блюдо {i+1}")
            ingredients = dish.get("ingredients", [])
            
            dish_detail = f"\n{self._get_dish_emoji(i)} {name}:\n"
            
            for ingredient in ingredients:
                ing_name = ingredient.get("name", "")
                weight = ingredient.get("weight_g", ingredient.get("weight", 0))
                calories = ingredient.get("calories_kcal", ingredient.get("calories", 0))
                proteins = ingredient.get("proteins_g", ingredient.get("proteins", 0))
                fats = ingredient.get("fats_g", ingredient.get("fats", 0))
                carbs = ingredient.get("carbs_g", ingredient.get("carbs", 0))
                
                if ing_name:
                    dish_detail += f"\n▫️{ing_name} ({weight} г) {calories} ккал\n"
                    dish_detail += f"Белки: {proteins} г\n"
                    dish_detail += f"Жиры: {fats} г\n"
                    dish_detail += f"Углеводы: {carbs} г\n"
            
            details.append(dish_detail)
        
        return "\n".join(details)
    
    def _format_recommendations(self, recommendations: list) -> str:
        """Форматирует рекомендации"""
        if not recommendations:
            return "Рекомендации не предоставлены"
        
        formatted = []
        for rec in recommendations:
            formatted.append(f"▫️{rec}")
        
        return "\n".join(formatted)
    
    def _create_structured_response_from_text(self, text: str) -> str:
        """Создает структурированный ответ из текста, когда JSON не найден"""
        try:
            # Разбиваем текст на строки
            lines = text.split('\n')
            dishes_description = []
            dishes_details = []
            
            # Ищем информацию о блюдах и ингредиентах
            current_dish = None
            current_ingredients = []
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Убираем кавычки если есть
                if line.startswith('"') and line.endswith('"'):
                    line = line[1:-1]
                
                # Ищем названия блюд (обычно содержат слова "блюдо", "салат", "суп" и т.д.)
                dish_keywords = ["блюдо", "салат", "суп", "гарнир", "основное", "десерт", "dish", "salad", "soup", "main"]
                if any(keyword in line.lower() for keyword in dish_keywords):
                    if current_dish and current_ingredients:
                        dishes_description.append(f"🥗 {current_dish} (состоит из {', '.join(current_ingredients)})")
                        dishes_details.append(f"\n🥗 {current_dish}:\n" + "\n".join([f"▫️{ing}" for ing in current_ingredients]))
                    
                    current_dish = line
                    current_ingredients = []
                
                # Ищем ингредиенты (обычно содержат названия продуктов)
                ingredient_keywords = ["г", "ккал", "белки", "жиры", "углеводы", "g", "kcal", "proteins", "fats", "carbs"]
                if any(keyword in line.lower() for keyword in ingredient_keywords):
                    current_ingredients.append(line)
            
            # Добавляем последнее блюдо
            if current_dish and current_ingredients:
                dishes_description.append(f"🥗 {current_dish} (состоит из {', '.join(current_ingredients)})")
                dishes_details.append(f"\n🥗 {current_dish}:\n" + "\n".join([f"▫️{ing}" for ing in current_ingredients]))
            
            # Если не нашли структурированную информацию, создаем простой формат
            if not dishes_description:
                # Ищем любую информацию о еде
                food_info = []
                for line in lines:
                    line = line.strip()
                    if line and any(keyword in line.lower() for keyword in ["калории", "белки", "жиры", "углеводы", "calories", "proteins", "fats", "carbs"]):
                        food_info.append(line)
                
                if food_info:
                    dishes_description = ["🍽️ Обнаружена информация о пищевой ценности"]
                    dishes_details = ["\n🍽️ Детали:\n" + "\n".join([f"▫️{info}" for info in food_info])]
                else:
                    # Если ничего не нашли, возвращаем исходный текст
                    return text
            
            # Формируем итоговый ответ
            result = "На тарелке изображены следующие ингредиенты:\n"
            result += "\n".join(dishes_description)
            result += "\n\n"
            result += "\n".join(dishes_details)
            result += "\n\n📌Общая калорийность и нутриенты:\n"
            result += "Информация извлечена из текста\n\n"
            result += "📉Рекомендации:\n"
            result += "▫️Рекомендуется проконсультироваться с диетологом для точной оценки"
            
            return result
            
        except Exception as e:
            print(f"❌ Ошибка создания структурированного ответа: {e}")
            return text

    def _get_dish_emoji(self, index: int) -> str:
        """Возвращает эмодзи для блюда по индексу"""
        emojis = ["🥗", "🍽️", "🥘", "🍲", "🥣", "🍜", "🍝", "🍛"]
        return emojis[index % len(emojis)]
