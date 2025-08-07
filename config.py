import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

class Config:
    """Конфигурация приложения"""
    
    # OpenAI настройки
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4.1-nano')
    OPENAI_EVALUATION_MODEL = os.getenv('OPENAI_EVALUATION_MODEL', 'o3-mini')
    
    # Brave Search настройки
    BRAVE_API_KEY = os.getenv('BRAVE_API_KEY')
    
    # Flask настройки
    FLASK_HOST = os.getenv('FLASK_HOST', '127.0.0.1')
    FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Настройки для подсказок
    MAX_SUGGESTIONS = int(os.getenv('MAX_SUGGESTIONS', 5))
    MIN_QUERY_LENGTH = int(os.getenv('MIN_QUERY_LENGTH', 2))
    
    @classmethod
    def validate(cls):
        """Валидация конфигурации"""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY не установлен в переменных окружения")
        
        return True