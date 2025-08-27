"""
Менеджер чатов для работы со списком чатов
"""
from imports.__imports__ import *
from .browser import Browser

class ChatManager(Browser):
    def __init__(self):
        super().__init__()
        self.chat_ids = []
    
    def get_chat_ids_with_numbering(self, wait_timeout=30):
        """Основной метод для получения списка чатов с нумерацией"""
        try:
            if not self.element_finder:
                print("Element finder не инициализирован")
                return []
                
            # Находим контейнер чатов
            container = self.element_finder.find_chat_container()
            if not container:
                return []
            
            # Ждем появления чатов в контейнере
            if not self.element_finder.wait_for_chats_to_appear(container, wait_timeout):
                print("Чаты не появились в контейнере в течение ожидания")
                return []
            
            # Находим все элементы чатов
            chat_items = self.element_finder.find_chat_items(container)
            if not chat_items:
                print("Элементы чатов не найдены после ожидания")
                return []
            
            # Нумеруем чаты
            enumerated_chats = self._enumerate_chat_items(chat_items)
            
            # Сохраняем результат в self.chat_ids
            self.chat_ids = enumerated_chats
            
            return enumerated_chats
            
        except Exception as e:
            print(f"Ошибка получения списка чатов: {e}")
            return []
    
    def _enumerate_chat_items(self, chat_items):
        """Нумерация чатов: последний = 0, первый = max_id"""
        if not chat_items:
            return []
        
        enumerated_chats = []
        total_items = len(chat_items)
        
        for index, chat_item in enumerate(chat_items):
            # Последний элемент получает id = 0, первый = total_items - 1
            chat_id = total_items - 1 - index
            enumerated_chats.append({
                'id': chat_id,
                'element': chat_item,
                'index': index
            })
        
        return enumerated_chats
    
    def get_chat_ids(self):
        """Возвращает текущий список чатов"""
        return self.chat_ids

    def get_chat_by_id(self, chat_id):
        """Получить чат по ID"""
        for chat in self.chat_ids:
            if chat['id'] == chat_id:
                return chat
        return None

    def refresh_chat_list(self):
        """Обновить список чатов"""
        return self.get_chat_ids_with_numbering()

    def get_total_chats(self):
        """Получить общее количество чатов"""
        return len(self.chat_ids)

    def print_chat_list(self):
        """Вывести список чатов для отладки"""
        if not self.chat_ids:
            print("Список чатов пуст")
            return
        
        print(f"Найдено {len(self.chat_ids)} чатов:")
        for chat in self.chat_ids:
            try:
                # Попытаемся получить текст элемента для отладки
                chat_text = chat['element'].text[:50] if chat['element'].text else "Нет текста"
                print(f"ID: {chat['id']}, Index: {chat['index']}, Text: {chat_text}...")
            except:
                print(f"ID: {chat['id']}, Index: {chat['index']}, Element: {chat['element']}")
    
    def analyze_image(self, file_path: str, user_id: int):
        """Анализ изображения (синхронный метод)"""
        self.create_new_chat()
        self.upload_image(file_path)
        self.input_message("""Задача: Проанализируй прикреплённое изображение пошагово. На каждом этапе выполняй анализ, а затем перепроверь себя, как если бы ты был другим независимым ИИ-аналитиком. После всех проверок сформируй финальный ответ в строгом формате JSON, без дополнительных комментариев. Шаг 1: Проверка, является ли изображение едой. Определи, изображена ли на картинке пища (готовое блюдо, продукт, напиток и т.п.). Учти возможные ложные признаки: игрушечная еда, рисунки, макеты, фаст-фуд из рекламы. Если это не еда — остановись и подготовь JSON с {"error": "not_food"}. Перепроверь себя как другой ИИ: Проанализируй вывод от первого "себя". Могла ли модель ошибиться? Например, из-за стилизации, освещения или ракурса? Подтверди или скорректируй вывод. Шаг 2: Оценка веса блюда. Если это еда: Оцени приблизительный вес в граммах. Используй визуальные ориентиры: размер тарелки (~20–25 см), столовые приборы, руки, известные продукты. Укажи диапазон (например, 280–350 г), если точность ограничена. Перепроверь себя как другой ИИ: Проверь логику оценки. Не переоценён ли объём из-за наслоения ингредиентов? Учтена ли глубина? Предложи альтернативный диапазон при необходимости. Шаг 3: Определение типа блюда, состав и БЖУ. Определи тип блюда (например: "паста карбонара", "греческий салат", "жареная курица с картошкой"). Перечисли основные ингредиенты (белки, овощи, соусы, крупы и т.д.). Рассчитай приблизительные БЖУ на всё блюдо: Белки (г), Жиры (г), Углеводы (г), Укажи возможные особенности: вегетарианское, веганское, безглютеновое, острое, высококалорийное и т.п. Перепроверь себя как другой ИИ: Проверь состав: не упущены ли скрытые компоненты (масло, майонез, сыр, сахар в соусе)? Пересчитай БЖУ на основе типичных данных (например, 100 г риса ≈ 28 г углеводов). Уточни или скорректируй. Шаг 4: Финальная сверка и уровень уверенности. Оцени: Уверенность в определении еды (низкая / средняя / высокая), Достоверность оценки веса (±X%), Надёжность БЖУ (учтены ли скрытые калории?), Ограничения (качество фото, неоднозначные ингредиенты). Шаг 5: Вывод в формате JSON. После всех шагов и перепроверок, верни строго следующий JSON-объект:{  "analysis": {    "is_food": true,    "confidence_food": "high | medium | low",    "description": "Краткое описание того, что изображено"  },  "weight": {    "estimated_grams": 300,    "confidence_weight": "medium",    "notes": "Оценка на основе стандартной тарелки диаметром ~22 см"  },  "dish": {    "predicted_name": "Паста с курицей в сливочном соусе",    "main_ingredients": [      "куриное филе",      "макароны",      "сливочный соус",      "лук",      "сыр пармезан",      "растительное масло"    ],    "dietary_tags": ["high-protein", "contains-dairy", "gluten"],    "portion_type": "основное блюдо"  },  "nutrition": {    "proteins_g": 35,    "fats_g": 28,    "carbohydrates_g": 45,    "calories_kcal": 580,    "confidence_nutrition": "medium",    "notes": "Предполагается наличие масла при жарке и сливок в соусе"  },  "verification": {    "rechecked_by_simulated_ai": true,    "consistency_check": "все данные перепроверены независимо",    "limitations": [      "невозможно точно определить количество масла",      "соус может содержать скрытые сахара"    ]  }}! Если это не еда, верни: {  "error": "not_food",  "message": "На изображении не обнаружена пища. Возможные причины: предметы быта, пейзаж, игрушки, животные и т.п.",  "confidence": "high"}""")
        self.send_message()
        return self.get_text_answer()
