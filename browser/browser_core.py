"""
Базовый класс для работы с браузером
Содержит только основные операции инициализации и управления браузером
"""
from imports.__imports__ import *

class BrowserCore:
    def __init__(self):
        self.driver = None
    
    def _create_chrome_options(self):
        """Создание нового объекта ChromeOptions для каждого запуска"""
        options = Options()
        options.add_argument('--incognito')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        return options
    
    def start_browser(self):
        """Запуск браузера с повторными попытками"""
        max_attempts = 10  
        retry_wait = 5
        
        for attempt in range(1, max_attempts + 1):
            try:
                print(f"Попытка {attempt}/{max_attempts}: Запуск браузера...")
                
                # Закрываем предыдущий браузер, если он был
                if self.driver:
                    try:
                        self.driver.quit()
                    except:
                        pass
                    self.driver = None
                
                # Запускаем новый браузер с новыми опциями
                options = self._create_chrome_options()
                self.driver = uc.Chrome(options=options)
                print("Браузер запущен успешно")
                
                # Переходим на сайт и проверяем готовность
                try:
                    self.driver.get("https://chat.qwen.ai")
                    if self._check_browser_ready():
                        return True
                    else:
                        print(f"Браузер не готов с попытки {attempt}")
                        if attempt < max_attempts:
                            time.sleep(retry_wait)
                except Exception as e:
                    print(f"Ошибка при переходе на сайт: {e}")
                    if attempt < max_attempts:
                        time.sleep(retry_wait)
                        
            except Exception as e:
                print(f"Ошибка при запуске браузера (попытка {attempt}): {e}")
                
                if attempt < max_attempts:
                    time.sleep(retry_wait)
        
        print(f"Не удалось запустить браузер после {max_attempts} попыток")
        return False
    
    def _check_browser_ready(self):
        """Проверка готовности браузера"""
        try:
            if not self.driver:
                return False
            
            current_url = self.driver.current_url
            page_title = self.driver.title
            
            if "qwen.ai" in current_url.lower():
                return True
            else:
                print(f"Браузер не готов: URL={current_url}, Title={page_title}")
                return False
                
        except Exception as e:
            print(f"Ошибка проверки готовности браузера: {e}")
            return False
    
    def close_browser(self):
        """Закрытие браузера"""
        try:
            if self.driver:
                self.driver.quit()
                print("Браузер закрыт")
                self.driver = None
            return True
        except Exception as e:
            print(f"Ошибка закрытия браузера: {e}")
            return False
