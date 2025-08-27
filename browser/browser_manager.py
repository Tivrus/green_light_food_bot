"""
Упрощенный менеджер браузеров для запуска нескольких браузеров с синхронизацией
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from imports.__imports__ import *
from typing import List, Dict, Optional, Any
from selenium.webdriver.remote.webelement import WebElement

class BrowserManager:
    def __init__(self):
        self.browsers: Dict[int, webdriver.Chrome] = {}
        self.browser_status: Dict[int, Dict] = {}
        self.all_ready = threading.Event()
        self.login_complete = threading.Event()
        self.chats_loaded = threading.Event()
        
        # Конфигурация
        self.site_url = "https://chat.qwen.ai"
        self.login_email = "tivruspod3@gmail.com"
        self.login_password = "3121mira"
        
    def start_browsers(self, num_browsers: int) -> bool:
        """
        Запускает указанное количество браузеров
        Каждый браузер выполняет логин и ждет загрузки чатов
        Браузеры синхронизируются между собой
        """
        print(f"🚀 Запуск {num_browsers} браузеров...")
        
        # Инициализация статусов
        for i in range(num_browsers):
            self.browser_status[i] = {
                'initialized': False,
                'logged_in': False,
                'chats_loaded': False,
                'ready': False,
                'busy': False
            }
        
        # Запуск браузеров в отдельных потоках с увеличенными интервалами
        threads = []
        for i in range(num_browsers):
            thread = threading.Thread(target=self._start_single_browser, args=(i,), daemon=True)
            threads.append(thread)
            thread.start()
            time.sleep(5)  # Увеличиваем задержку между запусками браузеров
        
        # Ожидание инициализации всех браузеров
        print("⏳ Ожидание инициализации всех браузеров...")
        for thread in threads:
            thread.join()
        
        # Проверка готовности всех браузеров
        ready_count = sum(1 for status in self.browser_status.values() if status['ready'])
        total_browsers = len(self.browser_status)
        
        print(f"📊 Итоговая статистика: {ready_count}/{total_browsers} браузеров готовы")
        
        if ready_count > 0:
            print("✅ Браузеры успешно запущены и готовы к работе")
            self.all_ready.set()
            return True
        else:
            print("❌ Не удалось запустить ни одного браузера")
            return False
    
    def _start_single_browser(self, browser_id: int):
        """Запуск одного браузера с полным циклом инициализации"""
        try:
            print(f"🔄 Запуск браузера {browser_id}...")
            
            # Создание браузера
            driver = self._create_browser()
            if not driver:
                print(f"❌ Не удалось создать браузер {browser_id}")
                return
            
            self.browsers[browser_id] = driver
            self.browser_status[browser_id]['initialized'] = True
            
            # Переход на сайт
            print(f"🌐 Переход на сайт для браузера {browser_id}...")
            driver.get(self.site_url)
            time.sleep(3)
            
            # Выполнение логина с повторными попытками
            login_attempts = 5  # Увеличиваем до 5 попыток
            login_success = False
            
            for attempt in range(login_attempts):
                print(f"🔐 Попытка логина {attempt + 1}/{login_attempts} для браузера {browser_id}...")
                
                if self._perform_login(browser_id):
                    self.browser_status[browser_id]['logged_in'] = True
                    print(f"✅ Логин выполнен для браузера {browser_id}")
                    login_success = True
                    break
                else:
                    print(f"❌ Попытка логина {attempt + 1} не удалась для браузера {browser_id}")
                    if attempt < login_attempts - 1:
                        print(f"⏳ Ожидание 5 секунд перед следующей попыткой...")
                        time.sleep(5)
            
            if not login_success:
                print(f"❌ Все попытки логина не удались для браузера {browser_id}")
                return
            
            # Ожидание загрузки чатов
            if self._wait_for_chats(browser_id):
                self.browser_status[browser_id]['chats_loaded'] = True
                print(f"✅ Чаты загружены для браузера {browser_id}")
            else:
                print(f"❌ Ошибка загрузки чатов для браузера {browser_id}")
                return
            
            # Помечаем браузер как готовый
            self.browser_status[browser_id]['ready'] = True
            print(f"✅ Браузер {browser_id} готов")
            
            # Если только один браузер, не ждем других
            if len(self.browser_status) == 1:
                print(f"✅ Браузер {browser_id} готов к работе (единственный)")
            else:
                # Проверка готовности других браузеров
                self._wait_for_other_browsers(browser_id)
            
        except Exception as e:
            print(f"❌ Ошибка в браузере {browser_id}: {e}")
    
    def _create_browser(self) -> Optional[webdriver.Chrome]:
        """Создание браузера без headless режима"""
        try:
            options = Options()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')
            # Убираем проблемные опции
            # options.add_experimental_option("excludeSwitches", ["enable-automation"])
            # options.add_experimental_option('useAutomationExtension', False)
            
            # Убираем headless режим
            # options.add_argument('--headless')
            
            # Используем автоматическое определение chromedriver
            driver = uc.Chrome(options=options)
            
            # Убираем признаки автоматизации
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            return driver
            
        except Exception as e:
            print(f"❌ Ошибка создания браузера: {e}")
            return None
    
    def _perform_login(self, browser_id: int) -> bool:
        """Выполнение логина в браузере"""
        try:
            driver = self.browsers[browser_id]
            wait = WebDriverWait(driver, 15)  # Увеличиваем таймаут
            
            print(f"🔍 Начинаем процесс логина для браузера {browser_id}...")
            
            # Ждем загрузки страницы с увеличенным временем
            time.sleep(5)
            
            # Проверяем, может быть уже залогинены
            if self._check_login_success(browser_id):
                print(f"✅ Браузер {browser_id} уже залогинен")
                return True
            else:
                print(f"🔍 Браузер {browser_id} не залогинен, начинаем процесс логина")
            
            # Обновляем страницу если нужно
            current_url = driver.current_url
            if "login" in current_url.lower() or "signin" in current_url.lower():
                print(f"🔄 Обновляем страницу для браузера {browser_id}...")
                driver.refresh()
                time.sleep(3)
            
            # Сначала ищем кнопку "Войти" для открытия формы логина
            login_button_selectors = [
                "button[aria-label='Log in']",
                "button[data-spm-anchor-id*='VVUUY5']",
                "button.bg-\\[\\#615CED\\]",
                "button:contains('Войти')",
                "button:contains('Log in')",
                "button:contains('Sign in')"
            ]
            
            login_button = None
            for selector in login_button_selectors:
                try:
                    login_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    break
                except:
                    continue
            
            if not login_button:
                # Попробуем найти по тексту
                try:
                    login_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Войти') or contains(text(), 'Log in') or contains(text(), 'Sign in')]")
                except:
                    pass
            
            if login_button:
                print(f"✅ Найдена кнопка логина для браузера {browser_id}")
                login_button.click()
                time.sleep(3)  # Увеличиваем время ожидания
            else:
                print(f"⚠️ Кнопка логина не найдена, ищем форму напрямую для браузера {browser_id}")
            
            # Ожидание появления формы логина
            print(f"🔍 Поиск формы логина для браузера {browser_id}...")
            
            # Поиск поля email
            email_selectors = [
                "input[type='email']",
                "input[name='email']",
                "input[placeholder*='email']",
                "input[placeholder*='Email']",
                "input[placeholder*='почта']",
                "input[placeholder*='Почта']",
                "input[type='text']"  # Добавляем общий селектор
            ]
            
            email_field = None
            for selector in email_selectors:
                try:
                    email_field = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                    break
                except:
                    continue
            
            if not email_field:
                print(f"❌ Не найдено поле email для браузера {browser_id}")
                return False
            
            # Ввод email
            email_field.clear()
            email_field.send_keys(self.login_email)
            time.sleep(2)
            
            # Поиск поля пароля
            password_selectors = [
                "input[type='password']",
                "input[name='password']",
                "input[placeholder*='password']",
                "input[placeholder*='Password']",
                "input[placeholder*='пароль']",
                "input[placeholder*='Пароль']"
            ]
            
            password_field = None
            for selector in password_selectors:
                try:
                    password_field = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                    break
                except:
                    continue
            
            if not password_field:
                print(f"❌ Не найдено поле пароля для браузера {browser_id}")
                return False
            
            # Ввод пароля
            password_field.clear()
            password_field.send_keys(self.login_password)
            time.sleep(2)
            
            # Поиск кнопки отправки формы
            submit_selectors = [
                "button[type='submit']",
                "button:contains('Login')",
                "button:contains('Войти')",
                "button:contains('Sign in')",
                "input[type='submit']",
                "button[class*='login']",
                "button[class*='submit']",
                "button[class*='bg-']",
                "button[class*='primary']"
            ]
            
            submit_button = None
            for selector in submit_selectors:
                try:
                    submit_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                    break
                except:
                    continue
            
            if not submit_button:
                # Попробуем найти по тексту
                try:
                    submit_button = driver.find_element(By.XPATH, "//button[contains(text(), 'Login') or contains(text(), 'Войти') or contains(text(), 'Sign in')]")
                except:
                    pass
            
            if not submit_button:
                print(f"❌ Не найдена кнопка отправки формы для браузера {browser_id}")
                return False
            
            # Нажатие кнопки отправки формы
            submit_button.click()
            time.sleep(8)  # Увеличиваем время ожидания после отправки
            
            # Проверка успешности входа с повторными попытками
            for check_attempt in range(3):
                print(f"🔍 Проверка логина {check_attempt + 1}/3 для браузера {browser_id}...")
                
                if self._check_login_success(browser_id):
                    return True
                else:
                    if check_attempt < 2:
                        print(f"⏳ Ожидание 5 секунд перед повторной проверкой...")
                        time.sleep(5)
                        
                        # Дополнительная попытка найти элементы чата с WebDriverWait
                        try:
                            wait = WebDriverWait(driver, 8)
                            chat_element = wait.until(EC.presence_of_element_located((By.XPATH, "//textarea | //div[@contenteditable='true'] | //div[contains(@class, 'chat')]")))
                            if chat_element:
                                print(f"✅ Найден элемент чата с WebDriverWait: {chat_element.tag_name}")
                                return True
                        except:
                            pass
            
            print(f"❌ Логин не прошел для браузера {browser_id}")
            return False
                
        except Exception as e:
            print(f"❌ Ошибка логина для браузера {browser_id}: {e}")
            return False
    
    def _check_login_success(self, browser_id: int) -> bool:
        """Проверка успешности логина"""
        try:
            driver = self.browsers[browser_id]
            current_url = driver.current_url
            
            print(f"🔍 Проверка логина для браузера {browser_id}, URL: {current_url}")
            
            # Проверяем, что мы не на странице логина
            if "login" in current_url.lower() or "signin" in current_url.lower():
                print(f"❌ Браузер {browser_id} все еще на странице логина")
                return False
            
            # Проверяем наличие элементов логина (если они есть, значит логин не прошел)
            login_indicators = [
                "//input[@type='email']",
                "//input[@type='password']",
                "//button[contains(text(), 'Log in')]",
                "//button[contains(text(), 'Войти')]",
                "//button[contains(text(), 'Sign in')]",
                "//form[contains(@class, 'login')]",
                "//div[contains(@class, 'login')]"
            ]
            
            for indicator in login_indicators:
                try:
                    element = driver.find_element(By.XPATH, indicator)
                    if element:
                        print(f"❌ Найден элемент логина: {indicator}")
                        return False
                except:
                    continue
            
            # Расширенный список индикаторов чата
            chat_indicators = [
                # Основные элементы чата
                "//textarea[contains(@placeholder, 'message')]",
                "//textarea[contains(@placeholder, 'сообщение')]",
                "//div[@contenteditable='true']",
                "//button[contains(@aria-label, 'Send')]",
                "//button[contains(text(), 'Send')]",
                "//button[contains(text(), 'Отправить')]",
                
                # Дополнительные элементы интерфейса
                "//div[contains(@class, 'chat')]",
                "//div[contains(@class, 'conversation')]",
                "//div[contains(@class, 'message')]",
                "//div[contains(@class, 'sidebar')]",
                "//div[contains(@class, 'conversations')]",
                "//div[contains(@class, 'main')]",
                "//div[contains(@class, 'container')]",
                
                # Элементы ввода
                "//textarea",
                "//input[@type='text']",
                "//div[@role='textbox']",
                
                # Кнопки и элементы управления
                "//button[contains(@class, 'send')]",
                "//button[contains(@class, 'submit')]",
                "//button[contains(@aria-label, 'submit')]"
            ]
            
            chat_found = False
            for indicator in chat_indicators:
                try:
                    element = driver.find_element(By.XPATH, indicator)
                    if element:
                        print(f"✅ Найден индикатор чата: {indicator}")
                        chat_found = True
                        break
                except:
                    continue
            
            if not chat_found:
                print(f"❌ Не найдены элементы чата для браузера {browser_id}")
                return False
            
            # Дополнительная проверка - ищем кнопку "New Chat" или "Новый чат"
            new_chat_indicators = [
                "//button[contains(text(), 'New Chat')]",
                "//button[contains(text(), 'Новый чат')]",
                "//button[contains(@aria-label, 'New Chat')]",
                "//button[contains(@class, 'new-chat')]",
                "//button[contains(@class, 'new')]",
                "//a[contains(text(), 'New Chat')]",
                "//a[contains(text(), 'Новый чат')]"
            ]
            
            for indicator in new_chat_indicators:
                try:
                    element = driver.find_element(By.XPATH, indicator)
                    if element:
                        print(f"✅ Найдена кнопка нового чата: {indicator}")
                        return True
                except:
                    continue
            
            # Если нашли элементы чата, но не нашли кнопку нового чата, все равно считаем успешным
            if chat_found:
                print(f"✅ Логин успешен для браузера {browser_id} (найдены элементы чата)")
                return True
            
            print(f"⚠️ Не найдены индикаторы успешного логина для браузера {browser_id}")
            return False
            
        except Exception as e:
            print(f"❌ Ошибка проверки логина для браузера {browser_id}: {e}")
            return False
    
    def _wait_for_chats(self, browser_id: int) -> bool:
        """Ожидание загрузки чатов"""
        try:
            driver = self.browsers[browser_id]
            wait = WebDriverWait(driver, 15)
            
            print(f"⏳ Ожидание загрузки чатов для браузера {browser_id}...")
            
            # Ожидание появления элементов чата
            chat_selectors = [
                "//div[contains(@class, 'chat')]",
                "//div[contains(@class, 'conversation')]",
                "//div[contains(@class, 'message')]",
                "//textarea[contains(@placeholder, 'message')]",
                "//textarea[contains(@placeholder, 'сообщение')]",
                "//div[contains(@class, 'sidebar')]",
                "//div[contains(@class, 'conversations')]"
            ]
            
            for selector in chat_selectors:
                try:
                    element = wait.until(EC.presence_of_element_located((By.XPATH, selector)))
                    if element:
                        print(f"✅ Чаты загружены для браузера {browser_id}")
                        return True
                except:
                    continue
            
            print(f"❌ Не удалось дождаться загрузки чатов для браузера {browser_id}")
            return False
            
        except Exception as e:
            print(f"❌ Ошибка ожидания чатов для браузера {browser_id}: {e}")
            return False
    
    def _wait_for_other_browsers(self, browser_id: int):
        """Ожидание готовности других браузеров"""
        print(f"⏳ Браузер {browser_id} ожидает готовности других браузеров...")
        
        # Проверяем каждые 3 секунды
        max_wait_time = 60  # Увеличиваем время ожидания до 60 секунд
        check_interval = 3
        waited_time = 0
        
        while waited_time < max_wait_time:
            ready_count = sum(1 for status in self.browser_status.values() if status['ready'])
            total_browsers = len(self.browser_status)
            
            print(f"📊 Готово: {ready_count}/{total_browsers} браузеров")
            
            if ready_count == total_browsers:
                print(f"✅ Все браузеры готовы! Браузер {browser_id} продолжает работу")
                return
            
            time.sleep(check_interval)
            waited_time += check_interval
        
        print(f"⚠️ Таймаут ожидания других браузеров для браузера {browser_id}")
        print(f"✅ Браузер {browser_id} продолжает работу без ожидания других")
    
    def get_browser(self, browser_id: int) -> Optional[webdriver.Chrome]:
        """Получение браузера по ID"""
        return self.browsers.get(browser_id)
    
    def get_all_browsers(self) -> Dict[int, webdriver.Chrome]:
        """Получение всех браузеров"""
        return self.browsers
    
    def close_all_browsers(self):
        """Закрытие всех браузеров"""
        print("🔄 Закрытие всех браузеров...")
        for browser_id, driver in self.browsers.items():
            try:
                driver.quit()
                print(f"✅ Браузер {browser_id} закрыт")
            except Exception as e:
                print(f"❌ Ошибка закрытия браузера {browser_id}: {e}")
        
        self.browsers.clear()
        self.browser_status.clear()
        print("✅ Все браузеры закрыты")
    
    def is_ready(self) -> bool:
        """Проверка готовности всех браузеров"""
        return all(status['ready'] for status in self.browser_status.values())

    def get_available_browser(self) -> Optional[int]:
        """Получение ID доступного браузера для обработки задачи"""
        try:
            # Ищем браузер, который готов к работе и не занят
            for browser_id, status in self.browser_status.items():
                if (status.get('ready', False) and 
                    not status.get('busy', False) and 
                    browser_id in self.browsers):
                    # Проверяем, что браузер действительно работает
                    try:
                        driver = self.browsers[browser_id]
                        # Простая проверка - пытаемся получить текущий URL
                        driver.current_url
                        return browser_id
                    except Exception:
                        # Браузер не отвечает, помечаем как неготовый
                        self.browser_status[browser_id]['ready'] = False
                        continue
            
            return None
        except Exception as e:
            print(f"❌ Ошибка поиска доступного браузера: {e}")
            return None

    def mark_browser_busy(self, browser_id: int):
        """Помечает браузер как занятый"""
        if browser_id in self.browser_status:
            self.browser_status[browser_id]['busy'] = True

    def mark_browser_available(self, browser_id: int):
        """Помечает браузер как доступный"""
        if browser_id in self.browser_status:
            self.browser_status[browser_id]['busy'] = False

    def restart_specific_browser(self, browser_id: int) -> bool:
        """Принудительно перезапускает конкретный браузер"""
        try:
            print(f"🔄 Принудительный перезапуск браузера {browser_id}...")
            
            # Закрываем старый браузер
            old_driver = self.browsers.get(browser_id)
            if old_driver:
                try:
                    old_driver.quit()
                except:
                    pass
            
            # Удаляем из словарей
            if browser_id in self.browsers:
                del self.browsers[browser_id]
            if browser_id in self.browser_status:
                del self.browser_status[browser_id]
            
            # Выполняем полную инициализацию
            self._start_single_browser(browser_id)
            
            # Проверяем результат
            if browser_id in self.browser_status and self.browser_status[browser_id].get('ready', False):
                print(f"✅ Браузер {browser_id} успешно перезапущен")
                return True
            else:
                print(f"❌ Не удалось перезапустить браузер {browser_id}")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка принудительного перезапуска браузера {browser_id}: {e}")
            return False

    def get_browser_status_summary(self) -> Dict[str, Any]:
        """Возвращает сводку статуса всех браузеров"""
        try:
            total_browsers = len(self.browser_status)
            ready_browsers = sum(1 for status in self.browser_status.values() if status.get('ready', False))
            busy_browsers = sum(1 for status in self.browser_status.values() if status.get('busy', False))
            working_browsers = sum(1 for browser_id in self.browsers.keys() if self.browsers[browser_id])
            
            return {
                "total": total_browsers,
                "ready": ready_browsers,
                "busy": busy_browsers,
                "working": working_browsers,
                "available": ready_browsers - busy_browsers
            }
        except Exception as e:
            print(f"❌ Ошибка получения сводки статуса: {e}")
            return {"error": str(e)}

    def restart_failed_browsers(self) -> bool:
        """Перезапускает браузеры, которые не работают"""
        try:
            failed_browsers = []
            
            # Проверяем каждый браузер
            for browser_id, driver in self.browsers.items():
                try:
                    # Проверяем, что браузер отвечает
                    driver.current_url
                except Exception:
                    failed_browsers.append(browser_id)
                    print(f"⚠️ Браузер {browser_id} не отвечает, будет перезапущен")
            
            # Перезапускаем неработающие браузеры
            for browser_id in failed_browsers:
                try:
                    # Закрываем старый браузер
                    old_driver = self.browsers.get(browser_id)
                    if old_driver:
                        old_driver.quit()
                    
                    # Создаем новый браузер
                    new_driver = self._create_browser()
                    if new_driver:
                        self.browsers[browser_id] = new_driver
                        self.browser_status[browser_id] = {
                            'initialized': True,
                            'logged_in': False,
                            'chats_loaded': False,
                            'ready': False,
                            'busy': False
                        }
                        
                        # Выполняем полную инициализацию
                        self._start_single_browser(browser_id)
                        print(f"✅ Браузер {browser_id} перезапущен")
                    else:
                        print(f"❌ Не удалось перезапустить браузер {browser_id}")
                        
                except Exception as e:
                    print(f"❌ Ошибка перезапуска браузера {browser_id}: {e}")
            
            return len(failed_browsers) == 0 or all(
                self.browser_status.get(bid, {}).get('ready', False) 
                for bid in failed_browsers
            )
            
        except Exception as e:
            print(f"❌ Ошибка перезапуска браузеров: {e}")
            return False

    # === Методы взаимодействия с чатом ===
    def upload_image(self, browser_id: int, image_path: str) -> bool:
        """Загрузка изображения в чат. Возвращает True при успехе."""
        try:
            driver = self.browsers.get(browser_id)
            if not driver:
                print(f"❌ Браузер {browser_id} не найден")
                return False

            abs_path = os.path.abspath(image_path)
            if not os.path.exists(abs_path):
                print(f"❌ Файл не найден: {abs_path}")
                return False

            wait = WebDriverWait(driver, 10)

            # Попытка найти input[type=file] напрямую
            file_input = None
            try:
                file_input = driver.find_element(By.XPATH, "//input[@type='file']")
            except Exception:
                file_input = None

            # Если инпут не найден, пытаемся нажать кнопку вложений, затем снова ищем инпут
            if not file_input:
                attach_button_xpaths = [
                    "//button[contains(@aria-label, 'Upload')]",
                    "//button[contains(@aria-label, 'Attach')]",
                    "//button[contains(., 'Загрузить')]",
                    "//button[contains(., 'Прикрепить')]",
                    "//button[contains(., 'Image')]",
                ]
                for xp in attach_button_xpaths:
                    try:
                        btn = wait.until(EC.element_to_be_clickable((By.XPATH, xp)))
                        btn.click()
                        time.sleep(0.5)
                        break
                    except Exception:
                        continue

                # Повторный поиск input
                try:
                    file_input = wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='file']")))
                except Exception:
                    file_input = None

            if not file_input:
                print("❌ Не удалось найти поле выбора файла")
                return False

            # Отправляем путь к файлу
            file_input.send_keys(abs_path)
            print(f"✅ Изображение отправлено: {abs_path}")
            return True
        except Exception as e:
            print(f"❌ Ошибка загрузки изображения: {e}")
            return False

    def _get_input_element(self, browser_id: int) -> Optional[WebElement]:
        """Возвращает элемент ввода сообщения (textarea или contenteditable)."""
        try:
            driver = self.browsers.get(browser_id)
            if not driver:
                print(f"❌ Браузер {browser_id} не найден")
                return None

            wait = WebDriverWait(driver, 10)
            # Ищем textarea или contenteditable поле
            input_locators = [
                (By.CSS_SELECTOR, "textarea"),
                (By.CSS_SELECTOR, "textarea[placeholder*='message']"),
                (By.CSS_SELECTOR, "textarea[placeholder*='сообщение']"),
                (By.XPATH, "//div[@contenteditable='true']"),
            ]
            for by, sel in input_locators:
                try:
                    return wait.until(EC.presence_of_element_located((by, sel)))
                except Exception:
                    continue

            print("❌ Поле ввода сообщения не найдено")
            return None
        except Exception as e:
            print(f"❌ Ошибка поиска поля ввода: {e}")
            return None

    def type_message(self, browser_id: int, text: str, clear: bool = True) -> bool:
        """Ввод текста сообщения в поле ввода.
        clear=True очистит поле перед вводом, False — добавит в конец.
        """
        try:
            input_elem = self._get_input_element(browser_id)
            if not input_elem:
                return False

            if clear:
                try:
                    input_elem.clear()
                except Exception:
                    # Если clear не поддерживается, отправим Ctrl+A и Delete
                    try:
                        input_elem.send_keys(Keys.CONTROL, 'a')
                        input_elem.send_keys(Keys.DELETE)
                    except Exception:
                        pass

            input_elem.send_keys(text)
            print("✅ Текст введен")
            return True
        except Exception as e:
            print(f"❌ Ошибка ввода сообщения: {e}")
            return False

    def append_message(self, browser_id: int, text: str) -> bool:
        """Добавляет текст в поле ввода (без очистки)."""
        return self.type_message(browser_id, text, clear=False)

    def type_message_in_chunks(self, browser_id: int, text: str, parts: int = 3, delay_between_parts: float = 0.2) -> bool:
        """Вставляет длинный текст по частям (3-4 куска).
        Текст делится на равные части, вставляется последовательно без отправки.
        """
        try:
            if not text:
                return True
            parts = max(2, min(4, parts))
            length = len(text)
            step = max(1, length // parts)
            chunks: List[str] = [text[i:i+step] for i in range(0, length, step)]

            # Первый кусок с очисткой
            if not self.type_message(browser_id, chunks[0], clear=True):
                return False
            time.sleep(delay_between_parts)

            # Остальные куски — дописываем
            for chunk in chunks[1:]:
                if not self.append_message(browser_id, chunk):
                    return False
                time.sleep(delay_between_parts)

            return True
        except Exception as e:
            print(f"❌ Ошибка вставки текста по частям: {e}")
            return False

    def send_message(self, browser_id: int) -> bool:
        """Отправка введенного сообщения (кнопкой или Enter)."""
        try:
            driver = self.browsers.get(browser_id)
            if not driver:
                print(f"❌ Браузер {browser_id} не найден")
                return False

            wait = WebDriverWait(driver, 10)

            # Сначала пытаемся найти кнопку отправки
            send_locators = [
                (By.CSS_SELECTOR, "button[aria-label*='Send']"),
                (By.CSS_SELECTOR, "button[type='submit']"),
                (By.XPATH, "//button[contains(., 'Send') or contains(., 'Отправить')]"),
            ]
            for by, sel in send_locators:
                try:
                    btn = wait.until(EC.element_to_be_clickable((by, sel)))
                    btn.click()
                    print("✅ Сообщение отправлено кнопкой")
                    return True
                except Exception:
                    continue

            # Фолбэк: отправляем Enter из textarea/contenteditable
            input_locators = [
                (By.CSS_SELECTOR, "textarea"),
                (By.XPATH, "//div[@contenteditable='true']"),
            ]
            for by, sel in input_locators:
                try:
                    elem = driver.find_element(by, sel)
                    elem.send_keys(Keys.ENTER)
                    print("✅ Сообщение отправлено Enter")
                    return True
                except Exception:
                    continue

            print("❌ Не удалось отправить сообщение")
            return False
        except Exception as e:
            print(f"❌ Ошибка отправки сообщения: {e}")
            return False

    def wait_for_response(self, browser_id: int, timeout: int = 60) -> bool:
        """Ожидает исчезновения элемента загрузки и появления ответа от ИИ."""
        try:
            driver = self.browsers.get(browser_id)
            if not driver:
                print(f"❌ Браузер {browser_id} не найден")
                return False

            print(f"⏳ Ожидание ответа от ИИ для браузера {browser_id}...")
            
            # Ищем элемент загрузки (иконка остановки)
            loading_selectors = [
                "//i[contains(@class, 'icon-StopIcon')]",
                "//i[contains(@class, 'iconfont') and contains(@class, 'leading-none')]",
                "//div[contains(@class, 'loading')]",
                "//div[contains(@class, 'spinner')]",
                "//i[contains(@class, 'icon') and contains(@class, 'Stop')]"
            ]
            
            # Ждем появления элемента загрузки
            loading_element = None
            for selector in loading_selectors:
                try:
                    loading_element = driver.find_element(By.XPATH, selector)
                    if loading_element:
                        print(f"✅ Найден элемент загрузки: {selector}")
                        break
                except:
                    continue
            
            if not loading_element:
                print(f"⚠️ Элемент загрузки не найден, ожидаем появления ответа...")
                # Если элемент загрузки не найден, ждем появления ответа
                return self._wait_for_response_fallback(browser_id, timeout)
            
            # Ждем исчезновения элемента загрузки
            start_time = time.time()
            while time.time() < start_time + timeout:
                try:
                    # Проверяем, что элемент все еще существует и видим
                    if not loading_element.is_displayed():
                        print(f"✅ Элемент загрузки исчез")
                        break
                except:
                    # Элемент исчез из DOM
                    print(f"✅ Элемент загрузки исчез из DOM")
                    break
                
                time.sleep(0.5)
            else:
                print(f"⚠️ Таймаут ожидания исчезновения элемента загрузки")
                return False
            
            # Ждем небольшую паузу для завершения рендеринга
            time.sleep(0.2)
            print(f"✅ Ответ от ИИ готов")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка ожидания ответа: {e}")
            return False
    
    def _wait_for_response_fallback(self, browser_id: int, timeout: int = 60) -> bool:
        """Fallback метод ожидания ответа по количеству сообщений"""
        try:
            driver = self.browsers.get(browser_id)
            if not driver:
                return False

            # Считаем текущее количество сообщений
            def count_messages() -> int:
                elems = driver.find_elements(By.XPATH,
                    "//div[contains(@class,'message') or contains(@class,'assistant') or contains(@class,'response') or contains(@class,'ai')]"
                )
                return len(elems)

            before = count_messages()
            end_time = time.time() + timeout
            while time.time() < end_time:
                time.sleep(1)
                if count_messages() > before:
                    print("✅ Получен новый ответ (fallback)")
                    return True
            print("⚠️ Таймаут ожидания ответа (fallback)")
            return False
        except Exception as e:
            print(f"❌ Ошибка fallback ожидания ответа: {e}")
            return False

    def get_last_response_text(self, browser_id: int) -> Optional[str]:
        """Возвращает текст последнего ответа ИИ, если найден."""
        try:
            driver = self.browsers.get(browser_id)
            if not driver:
                print(f"❌ Браузер {browser_id} не найден")
                return None

            # Расширенный список селекторов для поиска ответов ИИ
            response_selectors = [
                "(//div[contains(@class,'message') or contains(@class,'assistant') or contains(@class,'response') or contains(@class,'ai')])[last()]",
                "(//div[contains(@class,'markdown-content-container')])[last()]",
                "(//div[contains(@class,'text-response-render-container')])[last()]",
                "(//div[contains(@class,'response-message-body')])[last()]",
                "(//div[@role='textbox' or @contenteditable='true'])[last()]",
                "(//div[contains(@class,'prose')])[last()]"
            ]
            
            candidates = None
            for selector in response_selectors:
                try:
                    candidates = driver.find_elements(By.XPATH, selector)
                    if candidates:
                        break
                except:
                    continue
            
            if not candidates:
                print("⚠️ Сообщения не найдены")
                return None
            
            # Берем последний элемент
            latest_element = candidates[-1]
            text = latest_element.text.strip()
            
            # Если текст пустой, попробуем получить innerHTML
            if not text:
                try:
                    text = latest_element.get_attribute('innerHTML')
                    if text:
                        # Убираем HTML теги
                        import re
                        text = re.sub(r'<[^>]+>', '', text)
                        text = text.strip()
                except:
                    pass
            
            if text:
                print(f"✅ Текст последнего ответа: {text[:120]}{'...' if len(text) > 120 else ''}")
                return text
            else:
                print("⚠️ Текст ответа пустой")
                return None
                
        except Exception as e:
            print(f"❌ Ошибка получения текста ответа: {e}")
            return None

    def create_new_chat(self, browser_id: int) -> bool:
        """Создает новый чат перед обработкой задачи"""
        try:
            driver = self.browsers.get(browser_id)
            if not driver:
                print(f"❌ Браузер {browser_id} не найден")
                return False

            wait = WebDriverWait(driver, 3)
            
            # Ищем кнопку "Новый чат"
            new_chat_selectors = [
                "//button[@id='sidebar-new-chat-button']",
                "//button[contains(@class, 'sidebar-new-chat')]",
                "//div[contains(@class, 'sidebar-new-chat')]",
                "//button[contains(text(), 'Новый чат')]",
                "//a[contains(text(), 'Новый чат')]",
                "//button[contains(@aria-label, 'New Chat')]",
                "//button[contains(@aria-label, 'новый чат')]"
            ]
            
            new_chat_button = None
            for selector in new_chat_selectors:
                try:
                    new_chat_button = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                    break
                except:
                    continue
            
            if new_chat_button:
                print(f"✅ Найдена кнопка нового чата для браузера {browser_id}")
                new_chat_button.click()

                print(f"✅ Новый чат создан для браузера {browser_id}")
                return True
            else:
                print(f"⚠️ Кнопка нового чата не найдена для браузера {browser_id}")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка создания нового чата для браузера {browser_id}: {e}")
            return False

    def get_full_response_text(self, browser_id: int) -> Optional[str]:
        """Возвращает полный текст ответа ИИ, включая форматированный контент"""
        try:
            driver = self.browsers.get(browser_id)
            if not driver:
                print(f"❌ Браузер {browser_id} не найден")
                return None

            # Ищем контейнер с ответом
            response_selectors = [
                "//div[contains(@class, 'response-message-body')]",
                "//div[contains(@class, 'markdown-content-container')]",
                "//div[contains(@class, 'text-response-render-container')]",
                "//div[contains(@class, 'message') and contains(@class, 'assistant')]",
                "//div[contains(@class, 'ai-response')]",
                "//div[contains(@class, 'prose')]",
                "//div[@role='textbox' or @contenteditable='true']"
            ]
            
            for selector in response_selectors:
                try:
                    elements = driver.find_elements(By.XPATH, selector)
                    if elements:
                        # Берем последний элемент (самый свежий ответ)
                        latest_element = elements[-1]
                        text = latest_element.text.strip()
                        
                        # Если текст пустой, попробуем получить innerHTML
                        if not text:
                            try:
                                text = latest_element.get_attribute('innerHTML')
                                if text:
                                    # Убираем HTML теги
                                    import re
                                    text = re.sub(r'<[^>]+>', '', text)
                                    text = text.strip()
                            except:
                                pass
                        
                        if text:
                            print(f"✅ Получен полный текст ответа: {text[:200]}...")
                            return text
                except:
                    continue
            
            # Если не нашли по селекторам, попробуем старый метод
            return self.get_last_response_text(browser_id)
            
        except Exception as e:
            print(f"❌ Ошибка получения полного текста ответа: {e}")
            return None

    # === Методы для работы с промптами и форматированием ===
    def analyze_food_with_prompt(self, browser_id: int, image_path: str = None) -> Dict[str, Any]:
        """Анализирует еду с использованием специального промпта"""
        try:
            from .prompt_manager import PromptManager
            from .response_formatter import ResponseFormatter
            from core.food_analyzer import FoodAnalyzer
            
            # Помечаем браузер как занятый
            self.mark_browser_busy(browser_id)
            
            try:
                prompt_manager = PromptManager()
                response_formatter = ResponseFormatter()
                food_analyzer = FoodAnalyzer()
                
                # 0) Создаем новый чат перед обработкой задачи
                print(f"🆕 Создаем новый чат для браузера {browser_id}")
                if not self.create_new_chat(browser_id):
                    print("⚠️ Не удалось создать новый чат, продолжаем в текущем")
                
                # 1) Загружаем изображение (сначала изображение, затем промпт)
                if image_path and os.path.exists(image_path):
                    if not self.upload_image(browser_id, image_path):
                        print("⚠️ Не удалось загрузить изображение")
                        return {"error": "upload_failed"}
                    # Небольшая пауза, чтобы UI подхватил файл
                    time.sleep(1.0)

                # 2) Отправляем промпт частями (3-4 куска)
                food_prompt = prompt_manager.get_food_analysis_prompt()
                if not self.type_message_in_chunks(browser_id, food_prompt, parts=4, delay_between_parts=0.4):
                    print("❌ Не удалось ввести промпт частями")
                    return {"error": "prompt_failed"}
                
                # Отправляем сообщение
                if not self.send_message(browser_id):
                    print("❌ Не удалось отправить промпт")
                    return {"error": "send_failed"}
                
                # Ждем ответа
                if not self.wait_for_response(browser_id, timeout=120):
                    print("❌ Ответ не получен")
                    return {"error": "response_timeout"}
                
                # Получаем полный ответ ИИ
                ai_response = self.get_full_response_text(browser_id)
                if not ai_response:
                    print("❌ Не удалось получить ответ")
                    return {"error": "no_response"}
                
                print(f"✅ Получен полный ответ от ИИ: {ai_response[:200]}...")
                
                # Форматируем ответ
                formatted_result = response_formatter.format_ai_response(ai_response)
                print(f"✅ Форматированный результат: {formatted_result}")
                
                # Сохраняем анализ если это еда и есть JSON данные
                if (formatted_result.get("is_food", False) and 
                    image_path and 
                    formatted_result.get("json_data") is not None):
                    food_analyzer.save_food_analysis(image_path, formatted_result)
                
                return formatted_result
                
            finally:
                # Помечаем браузер как доступный после завершения работы
                self.mark_browser_available(browser_id)
            
        except Exception as e:
            print(f"❌ Ошибка анализа еды: {e}")
            # Убеждаемся, что браузер помечен как доступный даже при ошибке
            self.mark_browser_available(browser_id)
            return {"error": str(e)}
    
    def send_formatted_message(self, browser_id: int, message: str) -> bool:
        """Отправляет сообщение и возвращает форматированный ответ"""
        try:
            from .response_formatter import ResponseFormatter
            
            # Вводим и отправляем сообщение
            if not self.type_message(browser_id, message):
                return False
            
            if not self.send_message(browser_id):
                return False
            
            # Ждем ответа
            if not self.wait_for_response(browser_id, timeout=90):
                return False
            
            # Получаем и форматируем ответ
            ai_response = self.get_last_response_text(browser_id)
            if not ai_response:
                return False
            
            response_formatter = ResponseFormatter()
            formatted_result = response_formatter.format_ai_response(ai_response)
            
            # Выводим форматированный ответ
            print("📋 Форматированный ответ:")
            print("=" * 60)
            print(formatted_result.get("formatted_text", ai_response))
            print("=" * 60)
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка отправки форматированного сообщения: {e}")
            return False
