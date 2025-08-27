"""
Класс для обработки изображений
Содержит логику конвертации, загрузки и работы с изображениями
"""
from imports.__imports__ import *

class ImageProcessor:
    pass
    
    def convert_to_jpg(self, img_path: str):
        """Конвертация изображения в JPG формат
        
        Args:
            img_path (str): Путь к исходному изображению
            
        Returns:
            tuple: (путь_к_сконвертированному_файлу, байты_файла, имя_файла)
        """
        try:
            abs_img_path = os.path.abspath(img_path)
            
            # Открываем изображение с помощью PIL
            with Image.open(abs_img_path) as img:
                # Проверяем, нужна ли конвертация
                needs_conversion = (img.format != 'JPEG' or img.mode != 'RGB')
                
                if needs_conversion:                    
                    # Конвертируем в RGB если это необходимо (для PNG с прозрачностью)
                    if img.mode in ('RGBA', 'LA', 'P'):
                        print(f"Конвертация из режима {img.mode} в RGB...")
                        # Создаем белый фон для изображений с прозрачностью
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        if img.mode == 'P':
                            img = img.convert('RGBA')
                        background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                        img = background
                    elif img.mode != 'RGB':
                        print(f"Конвертация из режима {img.mode} в RGB...")
                        img = img.convert('RGB')
                    
                    # Создаем путь для нового JPG файла
                    base_name = os.path.splitext(abs_img_path)[0]
                    converted_img_path = base_name + ".jpg"
                    
                    # Проверяем, не существует ли уже JPG файл с таким именем
                    if os.path.exists(converted_img_path) and converted_img_path != abs_img_path:
                        print(f"⚠️ JPG файл уже существует: {converted_img_path}")
                        # Добавляем суффикс для избежания конфликта
                        counter = 1
                        while True:
                            test_path = f"{base_name}_converted_{counter}.jpg"
                            if not os.path.exists(test_path):
                                converted_img_path = test_path
                                break
                            counter += 1
                    
                    # Сохраняем как JPG на диск
                    img.save(converted_img_path, format='JPEG', quality=95, optimize=True)
                   
                    # Читаем байты нового файла
                    with open(converted_img_path, 'rb') as file:
                        file_bytes = file.read()
                        
                    # Удаляем исходный файл, если он отличается от нового
                    if abs_img_path != converted_img_path:
                        try:
                            # Небольшая задержка для завершения всех операций с файлом
                            time.sleep(0.1)
                            
                            # Проверяем, что файл существует перед удалением
                            if os.path.exists(abs_img_path):
                                os.remove(abs_img_path)
                                print(f"✅ Исходный файл удален: {abs_img_path}")
                            else:
                                print(f"ℹ️ Исходный файл уже не существует: {abs_img_path}")
                        except PermissionError:
                            print(f"⚠️ Нет прав на удаление файла: {abs_img_path}")
                        except Exception as del_error:
                            print(f"❌ Не удалось удалить исходный файл: {del_error}")
                    
                    # Обновляем путь к файлу
                    abs_img_path = converted_img_path
                    name_img = os.path.basename(converted_img_path)
                    
                else:
                    # Читаем исходный файл
                    with open(abs_img_path, 'rb') as file:
                        file_bytes = file.read()
                    name_img = os.path.basename(abs_img_path)
                
                return abs_img_path, file_bytes, name_img
                
        except Exception as img_error:
            print(f"Ошибка при конвертации изображения: {img_error}")
            print("Попытка загрузки исходного файла без конвертации...")
            # Если конвертация не удалась, используем исходный файл
            abs_img_path = os.path.abspath(img_path)
            with open(abs_img_path, 'rb') as file:
                file_bytes = file.read()
            # Сохраняем исходное имя файла при fallback
            name_img = os.path.basename(abs_img_path)
            return abs_img_path, file_bytes, name_img
    
    def create_upload_script(self, file_bytes, filename):
        """Создание JavaScript кода для загрузки изображения
        
        Args:
            file_bytes (bytes): Байты файла изображения
            filename (str): Имя файла
            
        Returns:
            str: JavaScript код для загрузки
        """
        img_size = len(file_bytes)
        byte_list = list(file_bytes)
        formatted_bytes = "[" + ",".join(map(str, byte_list)) + "]"
        
        js_code = f'''var byteArray = new Uint8Array({formatted_bytes});

        var file = new File([byteArray], "{filename}", {{ type: "image/jpeg" }});

        var dataTransfer = new DataTransfer();
        dataTransfer.items.add(file);

        var fileInput = document.querySelector('#filesUpload');
        if (fileInput) {{
            fileInput.files = dataTransfer.files;
            fileInput.dispatchEvent(new Event('input', {{ bubbles: true }}));
            fileInput.dispatchEvent(new Event('change', {{ bubbles: true }}));
        }}

        // Эмулируем отправку аналитики (если требуется)
        if (typeof sendAplusEvent === 'function') {{
            sendAplusEvent('uploadedFileData', {{
                typarm1: 'web',
                typarm2: 'af4ce4b0-88a1-4327-968f-082f213030f2',
                typarm3: 'prod',
                typarm4: 'qwen_chat',
                typarm5: 'product',
                orgid: 'tongyi',
                c1: '',
                c4: '78a8771c-abb8-43b1-ae19-685afe318019',
                c5: '{filename}',
                c6: 'image/jpeg',
                c7: JSON.stringify({{
                    name: '{filename}',
                    size: {img_size},
                    content_type: 'image/jpeg'
                }}),
                c8: 'uploaded'
            }});
        }} else {{
            console.warn("Функция sendAplusEvent не определена.");
        }}

        // Скрываем элемент
        fileInput.style.display = 'none';'''
        
        return js_code
