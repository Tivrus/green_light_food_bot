"""
Утилиты для работы с текстом
"""
from imports.__imports__ import *

class TextUtils:
    @staticmethod
    def clean_text_response(text, remove_before_brace=True):
        """Очистка текстового ответа
        
        Args:
            text (str): Исходный текст
            remove_before_brace (bool): Убирать ли символы до первой фигурной скобки
            
        Returns:
            str: Очищенный текст
        """
        if not text:
            return text
            
        if remove_before_brace:
            brace_index = text.find('{')
            if brace_index != -1:
                cleaned_text = text[brace_index:]
                print(f"Текст очищен: убрано {brace_index} символов до первой фигурной скобки")
                return cleaned_text
            else:
                print("Фигурная скобка '{' не найдена в тексте")
                
        return text
    
    @staticmethod
    def type_text_slowly(element, text, min_delay=0.0001, max_delay=0.0003):
        """Печать текста по словам с быстрыми задержками для имитации человеческого ввода
        
        Args:
            element: Веб-элемент для ввода текста
            text (str): Текст для ввода
            min_delay (float): Минимальная задержка между словами
            max_delay (float): Максимальная задержка между словами
        """
        import random
        
        try:
            # Очищаем поле перед вводом
            element.clear()
            
            # Разбиваем текст на слова, сохраняя пробелы и знаки препинания
            words = text.split(' ')
            
            for i, word in enumerate(words):
                element.send_keys(word)
                
                # Добавляем пробел, если это не последнее слово
                if i < len(words) - 1:
                    element.send_keys(' ')
                
                # Случайная задержка между словами
                delay = random.uniform(min_delay, max_delay)
                
                # Увеличиваем задержку для знаков препинания
                if any(punct in word for punct in '.,!?;:'):
                    delay = random.uniform(0.0003, 0.0006)
                # Увеличиваем задержку для окончания предложений
                elif any(punct in word for punct in '.!?'):
                    delay = random.uniform(0.0005, 0.0010)
                
                time.sleep(delay)
                
            print(f"Текст введен по словам с имитацией печати ({len(words)} слов, {len(text)} символов)")
            
        except Exception as e:
            print(f"Ошибка при печати текста: {e}")
            # Fallback - вставляем текст обычным способом
            element.clear()
            element.send_keys(text)
