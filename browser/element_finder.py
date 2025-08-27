"""
Класс для поиска элементов на веб-странице
Централизует всю логику поиска элементов
"""
from imports.__imports__ import *

class ElementFinder:
    def __init__(self, driver):
        self.driver = driver
    
    def find_textarea(self):
        """Поиск поля ввода сообщений"""
        if not self.driver:
            print("Ошибка: браузер не инициализирован")
            return None
            
        textarea_selectors = [
            {"type": "ID", "selector": "chat-input"},
            {"type": "XPATH", "selector": "//textarea[@placeholder='Чем я могу помочь вам сегодня?']"},
            {"type": "XPATH", "selector": "//textarea[@placeholder='How can I help you today?']"},
            {"type": "XPATH", "selector": "//textarea[@id='chat-input']"},
            {"type": "XPATH", "selector": "//textarea[@placeholder]"},
            {"type": "XPATH", "selector": "//textarea[contains(@class, 'chat-input')]"},
            {"type": "XPATH", "selector": "//textarea[contains(@class, 'message-input')]"},
            {"type": "XPATH", "selector": "//textarea[contains(@class, 'input')]"},
            {"type": "XPATH", "selector": "//div[@contenteditable='true']"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'chat-input')]"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'message-input')]"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'input') and @contenteditable='true']"},
            {"type": "CSS", "selector": "textarea#chat-input"},
            {"type": "CSS", "selector": "textarea[placeholder]"},
            {"type": "CSS", "selector": "div[contenteditable='true']"}
        ]
        
        return self._find_element_with_selectors(textarea_selectors, "поле ввода сообщения")
    

    
    def find_send_button(self):
        """Поиск кнопки отправки сообщения"""
        send_button_selectors = [
            {"type": "ID", "selector": "send-message-button"},
            {"type": "XPATH", "selector": "//button[@id='send-message-button']"},
            {"type": "XPATH", "selector": "//button[contains(@class, '_sendMessageButton_')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'bg-purple-500') and @type='submit']"},
            {"type": "XPATH", "selector": "//button[@type='submit']//i[contains(@class, 'icon-line-arrow-up')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'chat-prompt-send-btn')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'send')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'submit')]"},
            {"type": "XPATH", "selector": "//button[contains(@aria-label, 'Send')]"},
            {"type": "XPATH", "selector": "//button[contains(@aria-label, 'Отправить')]"},
            {"type": "XPATH", "selector": "//button[contains(@title, 'Send')]"},
            {"type": "XPATH", "selector": "//button[contains(@title, 'Отправить')]"},
            {"type": "XPATH", "selector": "//button[@type='submit']"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'send-button')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'submit-button')]"},
            {"type": "CSS", "selector": "button#send-message-button"},
            {"type": "CSS", "selector": "button[type='submit']"},
            {"type": "CSS", "selector": "button.send-button"},
            {"type": "CSS", "selector": "button.submit-button"}
        ]
        
        return self._find_clickable_element_with_selectors(send_button_selectors, "кнопка отправки")
    
    def find_text_answer(self):
        """Поиск текстового ответа"""
        text_answer_selectors = [
            {"type": "CSS", "selector": ".text-response-render-container"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'text-response-render-container')]"},
            {"type": "CSS", "selector": "p[data-spm-anchor-id]"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'text-response-render-container')]//p"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'text-response-render-container')]//div"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'response')]//p"},
            {"type": "CSS", "selector": "[data-spm-anchor-id]"}
        ]
        
        return self._find_visible_element_with_text(text_answer_selectors, "текстовый ответ")
    
    def find_spinner(self):
        """Поиск спиннера загрузки"""
        spinner_selectors = [
            {"type": "XPATH", "selector": "//div[contains(@class, 'flex justify-center text-center')]//svg[contains(@class, 'spinner_ajPY')]"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'flex justify-center')]//svg[contains(@class, 'spinner')]"},
            {"type": "XPATH", "selector": "//svg[contains(@class, 'spinner_ajPY')]"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'flex justify-center text-center')]//svg"},
            {"type": "XPATH", "selector": "//div[contains(@style, 'width: 44px')]//svg"}
        ]
        
        return self._find_element_with_selectors(spinner_selectors, "спиннер")
    
    def find_new_chat_button(self):
        """Поиск кнопки 'Новый чат'"""
        new_chat_button_selectors = [
            {"type": "XPATH", "selector": "//a[contains(@class, 'sidebar-new-chat')]"},
            {"type": "XPATH", "selector": "//button[contains(text(), 'Новый чат')]"},
            {"type": "XPATH", "selector": "//button[contains(text(), 'New chat')]"},
            {"type": "XPATH", "selector": "//a[contains(text(), 'Новый чат')]"},
            {"type": "XPATH", "selector": "//a[contains(text(), 'New chat')]"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'new-chat')]"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'sidebar-new-chat')]"},
            {"type": "XPATH", "selector": "//button[contains(@aria-label, 'New chat')]"},
            {"type": "XPATH", "selector": "//button[contains(@aria-label, 'новый чат')]"},
            {"type": "XPATH", "selector": "//*[contains(@class, 'new-chat') and contains(@role, 'button')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'new-chat')]"},
            {"type": "XPATH", "selector": "//a[contains(@href, 'new')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'create-chat')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'add-chat')]"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'create-chat')]"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'add-chat')]"},
            {"type": "CSS", "selector": ".new-chat"},
            {"type": "CSS", "selector": ".sidebar-new-chat"},
            {"type": "CSS", "selector": ".create-chat"},
            {"type": "CSS", "selector": ".add-chat"}
        ]
        
        return self._find_element_with_selectors(new_chat_button_selectors, "кнопка 'Новый чат'")
    
    def find_login_button(self):
        """Поиск кнопки входа"""
        login_button_selectors = [
            {"type": "XPATH", "selector": "//button[contains(text(), 'Войти')]"},
            {"type": "XPATH", "selector": "//button[contains(text(), 'Log in')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'bg-[#615CED]') and contains(text(), 'Войти')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'bg-[#615CED]') and contains(text(), 'Log in')]"},
            {"type": "XPATH", "selector": "//button[@aria-label='Log in']"},
            {"type": "XPATH", "selector": "//button[@aria-label='Войти']"},
            {"type": "XPATH", "selector": "//button[@data-spm-anchor-id='a2ty_o01.29997169.0.i0.3d4dc921752n2b']"},
            {"type": "CSS", "selector": "button.bg-\\[\\#615CED\\]"},
            {"type": "XPATH", "selector": "//button[contains(@class, '615CED')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'login')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'signin')]"},
            {"type": "XPATH", "selector": "//a[contains(text(), 'Войти')]"},
            {"type": "XPATH", "selector": "//a[contains(text(), 'Log in')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'primary') and contains(text(), 'Войти')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'primary') and contains(text(), 'Log in')]"}
        ]
        
        return self._find_clickable_element_with_selectors(login_button_selectors, "кнопка входа")
    
    def find_email_field(self):
        """Поиск поля email"""
        email_selectors = [
            {"type": "CSS", "selector": "input[type='email'][name='email']"},
            {"type": "CSS", "selector": "input[type='email']"},
            {"type": "XPATH", "selector": "//input[@placeholder='Введите вашу электронную почту']"},
            {"type": "XPATH", "selector": "//input[@placeholder='Enter your email']"},
            {"type": "XPATH", "selector": "//input[@type='email']"},
            {"type": "XPATH", "selector": "//input[contains(@placeholder, 'email') or contains(@placeholder, 'почту')]"},
            {"type": "XPATH", "selector": "//input[contains(@placeholder, 'Email')]"},
            {"type": "XPATH", "selector": "//input[@name='email']"},
            {"type": "XPATH", "selector": "//input[@id='email']"},
            {"type": "XPATH", "selector": "//input[contains(@class, 'email')]"},
            {"type": "XPATH", "selector": "//input[contains(@aria-label, 'email')]"},
            {"type": "XPATH", "selector": "//input[contains(@aria-label, 'почту')]"}
        ]
        
        return self._find_clickable_element_with_selectors(email_selectors, "поле email")
    
    def find_password_field(self):
        """Поиск поля пароля"""
        password_selectors = [
            {"type": "CSS", "selector": "input[type='password']"},
            {"type": "XPATH", "selector": "//input[@placeholder='Введите ваш пароль']"},
            {"type": "XPATH", "selector": "//input[@placeholder='Enter your password']"},
            {"type": "XPATH", "selector": "//input[@type='password']"},
            {"type": "XPATH", "selector": "//input[contains(@placeholder, 'пароль') or contains(@placeholder, 'password')]"},
            {"type": "XPATH", "selector": "//input[@name='password']"},
            {"type": "XPATH", "selector": "//input[@id='password']"},
            {"type": "XPATH", "selector": "//input[contains(@class, 'password')]"},
            {"type": "XPATH", "selector": "//input[contains(@aria-label, 'password')]"},
            {"type": "XPATH", "selector": "//input[contains(@aria-label, 'пароль')]"}
        ]
        
        return self._find_clickable_element_with_selectors(password_selectors, "поле пароля")
    
    def find_stop_button(self):
        """Поиск кнопки остановки генерации"""
        stop_button_selectors = [
            {"type": "XPATH", "selector": "//button[contains(@class, 'text-purple-500') and contains(@class, 'hover:text-purple-400')]//i[contains(@class, 'icon-StopIcon')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'text-purple-500')]//i[contains(@class, 'icon-StopIcon')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'hover:text-purple-400')]//i[contains(@class, 'icon-StopIcon')]"},
            {"type": "XPATH", "selector": "//i[contains(@class, 'icon-StopIcon')]"},
            {"type": "XPATH", "selector": "//button//i[contains(@class, 'icon-StopIcon')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'size-8')]//i[contains(@class, 'icon-StopIcon')]"},
            {"type": "XPATH", "selector": "//button[contains(@class, 'rounded-full')]//i[contains(@class, 'icon-StopIcon')]"},
            {"type": "XPATH", "selector": "//i[contains(@class, 'icon-StopIcon') and contains(@style, 'text-30')]"}
        ]
        
        return self._find_elements_with_selectors(stop_button_selectors, "кнопка остановки")
    
    # Чат-контейнеры и элементы
    def find_chat_container(self):
        """Поиск контейнера со списком чатов"""
        container_selectors = [
            {"type": "CLASS", "selector": "list-folder-pt"},
            {"type": "XPATH", "selector": "//div[@class='list-folder-pt']"},
            {"type": "XPATH", "selector": "//div[contains(@class, 'list-folder-pt')]"},
            {"type": "CSS", "selector": ".list-folder-pt"},
            {"type": "CSS", "selector": "div.list-folder-pt"}
        ]
        
        return self._find_element_with_selectors(container_selectors, "контейнер чатов")
    
    def find_chat_items(self, container):
        """Поиск всех элементов чатов в контейнере"""
        chat_item_selectors = [
            {"type": "XPATH", "selector": ".//div[@class='chat-item-drag  group']"},
            {"type": "XPATH", "selector": ".//div[contains(@class, 'chat-item-drag') and contains(@class, 'group')]"},
            {"type": "XPATH", "selector": ".//div[contains(@class, 'chat-item-drag')]"},
            {"type": "CSS", "selector": "div.chat-item-drag.group"},
            {"type": "CSS", "selector": ".chat-item-drag.group"}
        ]
        
        exclude_selectors = [
            ".//div[@class='list-folder-chats']",
            ".//div[contains(@class, 'list-folder-chats')]"
        ]
        
        for selector_info in chat_item_selectors:
            try:
                if selector_info["type"] == "CSS":
                    chat_items = container.find_elements(By.CSS_SELECTOR, selector_info["selector"])
                else:
                    chat_items = container.find_elements(By.XPATH, selector_info["selector"])
                
                if chat_items:
                    # Исключаем элементы с классом 'list-folder-chats'
                    filtered_items = []
                    for item in chat_items:
                        is_excluded = False
                        for exclude_selector in exclude_selectors:
                            try:
                                exclude_elements = container.find_elements(By.XPATH, exclude_selector)
                                for exclude_element in exclude_elements:
                                    if item == exclude_element or exclude_element in item.find_elements(By.XPATH, ".//*"):
                                        is_excluded = True
                                        break
                                if is_excluded:
                                    break
                            except:
                                continue
                        
                        if not is_excluded:
                            filtered_items.append(item)
                    
                    if filtered_items:
                        return filtered_items
            except Exception as e:
                continue
        
        print("Не удалось найти элементы чатов")
        return []
    
    # Вспомогательные методы
    def _find_element_with_selectors(self, selectors, element_name, check_clickable=False, check_text=False):
        """Универсальный метод поиска элемента по списку селекторов"""
        for selector_info in selectors:
            try:
                element = self._get_element_by_selector(selector_info)
                if not element or not element.is_displayed():
                    continue
                    
                # Дополнительные проверки
                if check_clickable and not element.is_enabled():
                    continue
                if check_text and not element.text.strip():
                    continue
                    
                return element
            except Exception:
                continue
        
        print(f"Не удалось найти {element_name}")
        return None
    
    def _find_clickable_element_with_selectors(self, selectors, element_name):
        """Поиск кликабельного элемента"""
        return self._find_element_with_selectors(selectors, element_name, check_clickable=True)
    
    def _find_visible_element_with_text(self, selectors, element_name):
        """Поиск видимого элемента с текстом"""
        return self._find_element_with_selectors(selectors, element_name, check_text=True)
    
    def _find_elements_with_selectors(self, selectors, element_name):
        """Поиск множества элементов"""
        for selector_info in selectors:
            try:
                elements = self._get_elements_by_selector(selector_info)
                visible_elements = [elem for elem in elements if elem.is_displayed()]
                if visible_elements:
                    return visible_elements
            except Exception:
                continue
        
        print(f"Не удалось найти {element_name}")
        return []
    
    def _get_element_by_selector(self, selector_info):
        """Получение элемента по селектору"""
        if selector_info["type"] == "ID":
            return self.driver.find_element(By.ID, selector_info["selector"])
        elif selector_info["type"] == "CSS":
            return self.driver.find_element(By.CSS_SELECTOR, selector_info["selector"])
        elif selector_info["type"] == "CLASS":
            return self.driver.find_element(By.CLASS_NAME, selector_info["selector"])
        else:  # XPATH
            return self.driver.find_element(By.XPATH, selector_info["selector"])
    
    def _get_elements_by_selector(self, selector_info):
        """Получение множества элементов по селектору"""
        if selector_info["type"] == "ID":
            return self.driver.find_elements(By.ID, selector_info["selector"])
        elif selector_info["type"] == "CSS":
            return self.driver.find_elements(By.CSS_SELECTOR, selector_info["selector"])
        elif selector_info["type"] == "CLASS":
            return self.driver.find_elements(By.CLASS_NAME, selector_info["selector"])
        else:  # XPATH
            return self.driver.find_elements(By.XPATH, selector_info["selector"])
    
    def wait_for_element_disappear(self, selectors, timeout=30):
        """Ожидание исчезновения элемента"""
        try:
            wait = WebDriverWait(self.driver, timeout)
            
            for selector_info in selectors:
                try:
                    if selector_info["type"] == "XPATH":
                        wait.until(EC.invisibility_of_element_located((By.XPATH, selector_info["selector"])))
                    elif selector_info["type"] == "CSS":
                        wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, selector_info["selector"])))
                    elif selector_info["type"] == "ID":
                        wait.until(EC.invisibility_of_element_located((By.ID, selector_info["selector"])))
                    
                    return True
                except:
                    continue
            
            return False
        except Exception as e:
            print(f"Ошибка ожидания исчезновения элемента: {e}")
            return False
    
    def wait_for_chats_to_appear(self, container, timeout=30):
        """Ожидание появления чатов в контейнере"""
        try:
            print(f"Ожидание появления чатов в контейнере (таймаут: {timeout} сек)...")
            
            wait = WebDriverWait(self.driver, timeout)
            
            chat_selectors = [
                ".//div[@class='chat-item-drag  group']",
                ".//div[contains(@class, 'chat-item-drag') and contains(@class, 'group')]",
                ".//div[contains(@class, 'chat-item-drag')]"
            ]
            
            for selector in chat_selectors:
                try:
                    wait.until(EC.presence_of_element_located((By.XPATH, selector)))
                    
                    chat_items = container.find_elements(By.XPATH, selector)
                    if chat_items:
                        filtered_items = self._filter_chat_items(container, chat_items)
                        if filtered_items:
                            print(f"Чаты появились! Найдено {len(filtered_items)} элементов")
                            return True
                except Exception:
                    continue
            
            print("Чаты не появились в течение таймаута")
            return False
            
        except Exception as e:
            print(f"Ошибка ожидания появления чатов: {e}")
            return False
    
    def _filter_chat_items(self, container, chat_items):
        """Фильтрация элементов чатов (исключение папок)"""
        filtered_items = []
        exclude_selectors = [
            ".//div[@class='list-folder-chats']",
            ".//div[contains(@class, 'list-folder-chats')]"
        ]
        
        for item in chat_items:
            is_excluded = False
            for exclude_selector in exclude_selectors:
                try:
                    exclude_elements = container.find_elements(By.XPATH, exclude_selector)
                    for exclude_element in exclude_elements:
                        if item == exclude_element or exclude_element in item.find_elements(By.XPATH, ".//*"):
                            is_excluded = True
                            break
                    if is_excluded:
                        break
                except:
                    continue
            
            if not is_excluded:
                filtered_items.append(item)
        
        return filtered_items
