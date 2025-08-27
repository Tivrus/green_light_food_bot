"""
Оптимизированный класс Browser для многопоточной работы
Использует композицию и улучшенную обработку ошибок
"""
from imports.__imports__ import *
from .browser_core import BrowserCore
from .element_finder import ElementFinder
from .image_processor import ImageProcessor
from .text_utils import TextUtils

class Browser(BrowserCore):
    def __init__(self):
        super().__init__()
        self.element_finder = None
        self.image_processor = ImageProcessor()
        self._lock = threading.RLock()
        
    def start_browser(self):
        """Запуск браузера и инициализация компонентов"""
        with self._lock:
            success = super().start_browser()
            if success and self.driver:
                self.element_finder = ElementFinder(self.driver)
            return success
    
    def create_new_chat(self):
        """Создание нового чата с улучшенной обработкой ошибок"""
        with self._lock:
            try:
                print("🔄 Создание нового чата...")
                
                time.sleep(1)
                
                # Пробуем через element_finder
                if self.element_finder:
                    new_chat_button = self.element_finder.find_new_chat_button()
                    if new_chat_button:
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", new_chat_button)
                        time.sleep(0.5)
                        new_chat_button.click()
                        time.sleep(1)
                        print("✅ Новый чат создан")
                        return True
                
                # Fallback: прямой поиск кнопки
                wait = WebDriverWait(self.driver, 8)
                new_chat_selectors = [
                    "//a[contains(@class, 'sidebar-new-chat')]",
                    "//button[contains(text(), 'Новый чат')]",
                    "//button[contains(text(), 'New chat')]",
                    "//a[contains(text(), 'Новый чат')]",
                    "//a[contains(text(), 'New chat')]",
                    "//div[contains(@class, 'new-chat')]",
                    "//button[contains(@aria-label, 'New chat')]",
                    "//button[contains(@aria-label, 'новый чат')]",
                    "//*[contains(@class, 'new-chat') and contains(@role, 'button')]",
                    "//button[contains(@class, 'new-chat')]",
                    "//a[contains(@href, 'new')]",
                    "//button[contains(@class, 'create-chat')]",
                    "//button[contains(@class, 'add-chat')]"
                ]
                
                for selector in new_chat_selectors:
                    try:
                        button = wait.until(EC.element_to_be_clickable((By.XPATH, selector)))
                        if button and button.is_displayed():
                            self.driver.execute_script("arguments[0].scrollIntoView(true);", button)
                            time.sleep(0.5)
                            button.click()
                            time.sleep(1)
                            print(f"✅ Новый чат создан через fallback: {selector}")
                            return True
                    except Exception:
                        continue
                
                # JavaScript fallback
                try:
                    js_code = """
                    var buttons = document.querySelectorAll('button, a, div');
                    for (var i = 0; i < buttons.length; i++) {
                        var btn = buttons[i];
                        var text = btn.textContent || btn.innerText || '';
                        var className = btn.className || '';
                        var ariaLabel = btn.getAttribute('aria-label') || '';
                        
                        if (text.toLowerCase().includes('новый чат') || 
                            text.toLowerCase().includes('new chat') ||
                            className.toLowerCase().includes('new-chat') ||
                            className.toLowerCase().includes('create-chat') ||
                            className.toLowerCase().includes('add-chat') ||
                            ariaLabel.toLowerCase().includes('new chat') ||
                            ariaLabel.toLowerCase().includes('новый чат')) {
                            btn.click();
                            return true;
                        }
                    }
                    return false;
                    """
                    result = self.driver.execute_script(js_code)
                    if result:
                        time.sleep(1)
                        print("✅ Новый чат создан через JavaScript")
                        return True
                except Exception as e:
                    print(f"❌ Ошибка создания чата через JavaScript: {e}")
                
                print("❌ Не удалось найти кнопку нового чата")
                return False
                
            except Exception as e:
                print(f"❌ Критическая ошибка создания нового чата: {e}")
                return False
    
    def input_message(self, message: str, use_typing=True, typing_threshold=50):
        """Ввод сообщения в чат"""
        with self._lock:
            try:
                textarea = self.element_finder.find_textarea() if self.element_finder else None
                if not textarea:
                    return False
                    
                if use_typing and len(message) >= typing_threshold:
                    print(f"Длинное сообщение ({len(message)} символов), используем имитацию печати...")
                    TextUtils.type_text_slowly(textarea, message)
                else:
                    print(f"Короткое сообщение ({len(message)} символов), обычный ввод...")
                    textarea.clear()
                    textarea.send_keys(message)
                    
                return True
                
            except Exception as e:
                print(f"Ошибка ввода сообщения: {e}")
                return False
    
    def send_message(self):
        """Отправка сообщения в чат"""
        with self._lock:
            try:
                send_btn = self.element_finder.find_send_button() if self.element_finder else None
                if send_btn:
                    send_btn.click()
                    return True
                return False
            except Exception as e:
                print(f"Ошибка отправки сообщения: {e}")
                return False
    
    def upload_image(self, img_path: str):
        """Загрузка изображения в чат"""
        with self._lock:
            try:
                if not self.driver:
                    print("❌ Браузер не инициализирован")
                    return False
                    
                if not os.path.exists(img_path):
                    print(f"❌ Файл не найден: {img_path}")
                    return False
                
                print(f"🖼️ Загружаем изображение: {os.path.abspath(img_path)}")

                # Конвертируем изображение
                try:
                    abs_img_path, file_bytes, name_img = self.image_processor.convert_to_jpg(img_path)
                    print(f"✅ Изображение сконвертировано: {name_img}, размер: {len(file_bytes)} байт")
                except Exception as e:
                    print(f"❌ Ошибка конвертации изображения: {e}")
                    return False

                # Создаем JavaScript код для загрузки
                js_code = self.image_processor.create_upload_script(file_bytes, name_img)
                print("✅ JavaScript код для загрузки создан")

                # Выполнение JavaScript
                print("🚀 Выполняем JavaScript код загрузки...")
                result = self.driver.execute_script(js_code)
                
                if result:
                    print("✅ JavaScript код выполнен успешно")
                else:
                    print("⚠️ JavaScript код выполнен, но вернул false")

                # Ждем обработки загрузки
                print("⏳ Ожидаем обработки загрузки...")
                time.sleep(2)
                
                # Проверяем загрузку
                try:
                    img_elements = self.driver.find_elements("tag name", "img")
                    print(f"🔍 Найдено {len(img_elements)} изображений на странице")
                    
                    file_inputs = self.driver.find_elements("css selector", "input[type='file']")
                    print(f"📁 Найдено {len(file_inputs)} input элементов для файлов")
                    
                    if file_inputs:
                        for i, input_elem in enumerate(file_inputs):
                            try:
                                files_count = self.driver.execute_script("return arguments[0].files.length;", input_elem)
                                print(f"📁 Input {i}: {files_count} файлов")
                            except:
                                print(f"📁 Input {i}: не удалось проверить файлы")
                    
                except Exception as e:
                    print(f"⚠️ Ошибка при проверке загрузки: {e}")

                # Ждем исчезновения спиннера
                try:
                    self.wait_for_spinner_disappear(timeout=10)
                    print("✅ Спиннер исчез")
                except Exception as e:
                    print(f"⚠️ Ошибка ожидания спиннера: {e}")

                print("✅ Изображение загружено успешно")
                return True
                
            except Exception as e:
                print(f"❌ Критическая ошибка загрузки изображения: {e}")
                import traceback
                traceback.print_exc()
                return False
    
    def get_text_answer(self, wait_for_completion=True, timeout=30):
        """Получение текстового ответа"""
        with self._lock:
            try:
                if wait_for_completion:
                    self.wait_for_stop_button_disappearance(timeout)
                
                text_answer = self.element_finder.find_text_answer() if self.element_finder else None
                if text_answer:
                    raw_text = text_answer.text
                    return TextUtils.clean_text_response(raw_text, remove_before_brace=True)
                
                return False
            except Exception as e:
                print(f"Ошибка получения текстового ответа: {e}")
                return False
    
    def wait_for_spinner_disappear(self, timeout: int = 60):
        """Ожидание исчезновения спиннера загрузки"""
        with self._lock:
            try:
                spinner = self.element_finder.find_spinner() if self.element_finder else None
                if not spinner:
                    print("Спиннер не найден, возможно сообщение уже отправлено")
                    return True
                
                wait = WebDriverWait(self.driver, timeout)
                
                spinner_selectors = [
                    {"type": "XPATH", "selector": "//div[contains(@class, 'flex justify-center text-center')]//svg[contains(@class, 'spinner_ajPY')]"},
                    {"type": "XPATH", "selector": "//div[contains(@class, 'flex justify-center')]//svg[contains(@class, 'spinner')]"},
                    {"type": "XPATH", "selector": "//svg[contains(@class, 'spinner_ajPY')]"},
                    {"type": "XPATH", "selector": "//div[contains(@class, 'flex justify-center text-center')]//svg"},
                    {"type": "XPATH", "selector": "//div[contains(@style, 'width: 44px')]//svg"}
                ]
                
                for selector_info in spinner_selectors:
                    try:
                        wait.until(EC.invisibility_of_element_located((By.XPATH, selector_info["selector"])))
                        print("Спиннер исчез")
                        return True
                    except:
                        continue
                
                print("Спиннер не исчез в течение таймаута")
                return False
                
            except Exception as e:
                print(f"Ошибка ожидания спиннера: {e}")
                return False
    
    def wait_for_stop_button_disappearance(self, timeout=30):
        """Ожидание исчезновения кнопки остановки генерации"""
        with self._lock:
            try:
                stop_buttons = self.element_finder.find_stop_button() if self.element_finder else None
                
                if not stop_buttons:
                    print("Кнопка остановки не обнаружена")
                    return True
                    
                wait = WebDriverWait(self.driver, timeout)
                for stop_button in stop_buttons:
                    if stop_button.is_displayed():
                        try:
                            wait.until(EC.invisibility_of_element(stop_button))
                            return True
                        except Exception:
                            continue
                
                return True
                
            except Exception as e:
                print(f"Ошибка при ожидании исчезновения кнопки остановки: {e}")
                return True
    
    def wait_for_generation_complete(self, timeout=30):
        """Публичный метод для ожидания завершения генерации ответа"""
        return self.wait_for_stop_button_disappearance(timeout)
    
    def login(self, email: str, password: str):
        """Вход в систему с улучшенной обработкой ошибок"""
        with self._lock:
            try:
                print(f"🔐 Попытка входа с email: {email}")
                
                wait = WebDriverWait(self.driver, 15)
                
                # Проверяем текущую страницу
                current_url = self.driver.current_url
                if "login" in current_url.lower() or "signin" in current_url.lower():
                    print("✅ Уже на странице логина")
                else:
                    # Ищем кнопку входа
                    login_button = self.element_finder.find_login_button() if self.element_finder else None
                    if not login_button:
                        print("❌ Кнопка 'Войти' не найдена")
                        try:
                            self.driver.get("https://chat.qwen.ai/login")
                            time.sleep(3)
                            print("🔄 Переход на страницу логина")
                        except Exception as e:
                            print(f"❌ Не удалось перейти на страницу логина: {e}")
                            return False
                    else:
                        try:
                            self.driver.execute_script("arguments[0].scrollIntoView(true);", login_button)
                            time.sleep(1)
                            login_button.click()
                            time.sleep(3)
                            print("✅ Клик по кнопке входа выполнен")
                        except Exception as e:
                            print(f"❌ Ошибка клика по кнопке входа: {e}")
                            return False
                
                # Ждем появления полей ввода
                time.sleep(2)
                
                # Поиск поля email
                email_field = self.element_finder.find_email_field() if self.element_finder else None
                if not email_field:
                    print("❌ Не удалось найти поле email")
                    try:
                        email_field = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='email']")))
                        print("✅ Поле email найдено через CSS селектор")
                    except:
                        try:
                            email_field = wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@type='email']")))
                            print("✅ Поле email найдено через XPath")
                        except:
                            print("❌ Поле email не найдено ни одним способом")
                            return False
                
                # Ввод email
                try:
                    email_field.clear()
                    time.sleep(0.5)
                    email_field.send_keys(email)
                    time.sleep(0.5)
                    print("✅ Email введен")
                except Exception as e:
                    print(f"❌ Ошибка ввода email: {e}")
                    return False
                
                # Поиск поля password
                password_field = self.element_finder.find_password_field() if self.element_finder else None
                if not password_field:
                    print("❌ Не удалось найти поле пароля")
                    try:
                        password_field = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='password']")))
                        print("✅ Поле пароля найдено через CSS селектор")
                    except:
                        try:
                            password_field = wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@type='password']")))
                            print("✅ Поле пароля найдено через XPath")
                        except:
                            print("❌ Поле пароля не найдено ни одним способом")
                            return False
                
                # Ввод пароля
                try:
                    password_field.clear()
                    time.sleep(0.5)
                    password_field.send_keys(password)
                    time.sleep(0.5)
                    print("✅ Пароль введен")
                except Exception as e:
                    print(f"❌ Ошибка ввода пароля: {e}")
                    return False
                
                # Попытка входа
                try:
                    password_field.send_keys(Keys.RETURN)
                    time.sleep(3)
                    print("✅ Enter нажат")
                    
                    if self._check_site_loaded():
                        print("✅ Авторизация прошла успешно")
                        return True
                    else:
                        print("❌ Авторизация прошла, но сайт не загрузился полностью")
                        return False
                        
                except Exception as e:
                    print(f"❌ Не удалось нажать Enter: {e}")
                    try:
                        submit_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))
                        submit_button.click()
                        time.sleep(3)
                        print("✅ Клик по кнопке входа выполнен")
                        
                        if self._check_site_loaded():
                            print("✅ Авторизация прошла успешно")
                            return True
                        else:
                            print("❌ Авторизация прошла, но сайт не загрузился полностью")
                            return False
                            
                    except Exception as e2:
                        print(f"❌ Не удалось найти кнопку входа: {e2}")
                        return False
                
            except Exception as e:
                print(f"❌ Критическая ошибка авторизации: {e}")
                return False
    
    def _check_site_loaded(self, timeout=10):
        """Проверка загрузки сайта после логина"""
        with self._lock:
            try:
                wait = WebDriverWait(self.driver, timeout)
                print("Проверка загрузки элементов сайта...")
                
                # Проверяем загрузку textarea
                textarea_loaded = False
                textarea_selectors = [
                    ("ID", "chat-input"),
                    ("XPATH", "//textarea[@placeholder='Чем я могу помочь вам сегодня?']"),
                    ("XPATH", "//textarea[@placeholder='How can I help you today?']"),
                    ("XPATH", "//textarea[@id='chat-input']"),
                    ("XPATH", "//textarea[@placeholder]"),
                    ("XPATH", "//textarea[contains(@class, 'chat-input')]"),
                    ("XPATH", "//textarea[contains(@class, 'message-input')]"),
                    ("XPATH", "//div[@contenteditable='true']"),
                    ("XPATH", "//div[contains(@class, 'chat-input')]"),
                    ("XPATH", "//div[contains(@class, 'message-input')]")
                ]
                
                for selector_type, selector in textarea_selectors:
                    try:
                        if selector_type == "ID":
                            element = wait.until(EC.presence_of_element_located((By.ID, selector)))
                        else:
                            element = wait.until(EC.presence_of_element_located((By.XPATH, selector)))
                        
                        if element and element.is_displayed():
                            textarea_loaded = True
                            print(f"✅ Найден элемент ввода: {selector}")
                            break
                    except Exception:
                        continue
                
                # Проверяем URL
                current_url = self.driver.current_url
                url_correct = "qwen.ai" in current_url.lower()
                
                # Проверяем наличие кнопки отправки
                send_button_loaded = False
                send_button_selectors = [
                    ("ID", "send-message-button"),
                    ("XPATH", "//button[@id='send-message-button']"),
                    ("XPATH", "//button[contains(@class, 'send')]"),
                    ("XPATH", "//button[contains(@class, 'submit')]"),
                    ("XPATH", "//button[@type='submit']"),
                    ("XPATH", "//button[contains(@aria-label, 'Send')]"),
                    ("XPATH", "//button[contains(@aria-label, 'Отправить')]")
                ]
                
                for selector_type, selector in send_button_selectors:
                    try:
                        if selector_type == "ID":
                            element = wait.until(EC.presence_of_element_located((By.ID, selector)))
                        else:
                            element = wait.until(EC.presence_of_element_located((By.XPATH, selector)))
                        
                        if element and element.is_displayed():
                            send_button_loaded = True
                            print(f"✅ Найдена кнопка отправки: {selector}")
                            break
                    except Exception:
                        continue
                
                # Считаем загрузку успешной
                success = url_correct and (textarea_loaded or send_button_loaded)
                
                if success:
                    print("✅ Сайт загружен успешно!")
                    print(f"📊 URL: {current_url}")
                    print(f"📝 Поле ввода: {'✅' if textarea_loaded else '❌'}")
                    print(f"📤 Кнопка отправки: {'✅' if send_button_loaded else '❌'}")
                else:
                    print("❌ Загрузка сайта неполная")
                    print(f"📊 URL: {current_url}")
                    print(f"📝 Поле ввода: {'✅' if textarea_loaded else '❌'}")
                    print(f"📤 Кнопка отправки: {'✅' if send_button_loaded else '❌'}")
                    
                return success
                
            except Exception as e:
                print(f"Ошибка при проверке загрузки сайта: {e}")
                return False
