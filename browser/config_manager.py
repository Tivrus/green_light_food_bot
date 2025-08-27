"""
Менеджер конфигурации для централизованного управления настройками
"""
from imports.__imports__ import *

class ConfigManager:
    def __init__(self, config_path='info/config.json'):
        self.config_path = config_path
        self._lock = asyncio.Lock()
    
    async def load_config(self) -> Dict[str, Any]:
        """
        Асинхронная загрузка конфигурации
        Returns:
            Dict[str, Any]: Конфигурация
        """
        async with self._lock:
            try:
                with open(self.config_path, 'r', encoding='utf-8') as file:
                    return json.load(file)
            except FileNotFoundError:
                return {}
    
    async def save_config(self, config: Dict[str, Any]) -> None:
        """
        Асинхронное сохранение конфигурации
        Args:
            config (Dict[str, Any]): Конфигурация для сохранения
        """
        async with self._lock:
            with open(self.config_path, 'w', encoding='utf-8') as file:
                json.dump(config, file, ensure_ascii=False, indent=4)
    
    async def get_setting(self, key: str, default=None):
        """Получить конкретную настройку"""
        config = await self.load_config()
        return config.get(key, default)
    
    async def set_setting(self, key: str, value):
        """Установить конкретную настройку"""
        config = await self.load_config()
        config[key] = value
        await self.save_config(config)
    
    async def get_admin_ids(self) -> List[int]:
        """Получить список ID администраторов"""
        config = await self.load_config()
        return config.get('admin_id', [])
    
    async def get_token(self) -> str:
        """Получить токен бота"""
        config = await self.load_config()
        return config.get('token', '')
    
    async def get_card_details(self) -> Dict[str, str]:
        """Получить реквизиты карты"""
        config = await self.load_config()
        return config.get('card_details', {})
