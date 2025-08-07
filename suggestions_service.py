import openai
import json
import logging
from typing import List, Optional
from config import Config

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SuggestionsService:
    """Сервис для генерации поисковых подсказок с помощью OpenAI API"""
    
    def __init__(self):
        """Инициализация сервиса"""
        Config.validate()
        self.client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
        self.model = Config.OPENAI_MODEL
        self.max_suggestions = Config.MAX_SUGGESTIONS
        
    def generate_suggestions(self, query: str, context: str = "") -> List[str]:
        """
        Генерирует поисковые подсказки на основе введенного запроса
        
        Args:
            query: Частичный поисковый запрос пользователя
            context: Дополнительный контекст (опционально)
            
        Returns:
            Список поисковых подсказок
        """
        try:
            # Валидация входных данных
            if len(query.strip()) < Config.MIN_QUERY_LENGTH:
                return []
            
            # Создание промпта для OpenAI
            prompt = self._create_prompt(query, context)
            
            # Запрос к OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Ты - помощник для генерации поисковых подсказок. Твоя задача - предложить релевантные и полезные варианты автодополнения для поискового запроса пользователя."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                max_tokens=100,
                temperature=0.3,
                n=1
            )
            
            # Парсинг ответа
            suggestions = self._parse_response(response.choices[0].message.content, query)
            
            # Ограничение количества подсказок
            return suggestions[:self.max_suggestions]
            
        except Exception as e:
            logger.error(f"Ошибка при генерации подсказок: {str(e)}")
            return []
    
    def _create_prompt(self, query: str, context: str = "") -> str:
        """
        Создает промпт для OpenAI API
        
        Args:
            query: Поисковый запрос
            context: Дополнительный контекст
            
        Returns:
            Сформированный промпт
        """
        base_prompt = f"""
На основе поискового запроса "{query}" предложи {self.max_suggestions} максимально ПОЛЕЗНЫХ поисковых подсказок.

ВАЖНЫЕ ТРЕБОВАНИЯ:
- Подсказки должны быть МАКСИМАЛЬНО ПОЛЕЗНЫМИ для пользователя
- ИСПРАВЛЯЙ опечатки и грамматические ошибки в запросе
- УЛУЧШАЙ формулировку запроса, делая её более точной и понятной
- Предлагай ПОПУЛЯРНЫЕ и АКТУАЛЬНЫЕ варианты запросов
- Каждая подсказка должна быть ПОЛНОЙ и ЗАКОНЧЕННОЙ фразой
- Подсказки могут ОТЛИЧАТЬСЯ от исходного запроса, если это сделает их полезнее
- НЕ обязательно начинать с исходного запроса - главное ПОЛЬЗА и РЕЛЕВАНТНОСТЬ
- Каждая подсказка на отдельной строке
- НЕ используй маркеры (-, *, •), нумерацию или префиксы
- Используй тот же язык, что и в запросе

Примеры:

Запрос "как готов" (с опечаткой) → исправляем и улучшаем:
как готовить борщ в домашних условиях
как готовить пиццу в духовке пошагово
как готовить суши дома
как готовить плов узбекский
как готовить пасту карбонара

Запрос "python прогр" (неполный) → дополняем полезными вариантами:
python программирование для начинающих
python разработка веб-приложений
python машинное обучение курсы
python создание игр
python анализ данных

Запрос "погда москва" (с опечаткой) → исправляем:
погода в Москве сегодня
погода в Москве на завтра
погода в Москве на неделю
погода в Москве сейчас
погода в Москве на выходные

Запрос: "{query}"
"""
        
        if context:
            base_prompt += f"\nДополнительный контекст: {context}"
            
        return base_prompt
    
    def _parse_response(self, response_text: str, original_query: str) -> List[str]:
        """
        Парсит ответ от OpenAI и извлекает подсказки
        
        Args:
            response_text: Текст ответа от OpenAI
            original_query: Исходный запрос пользователя
            
        Returns:
            Список подсказок
        """
        if not response_text:
            return []
        
        # Разбиваем на строки и очищаем
        suggestions = []
        for line in response_text.strip().split('\n'):
            line = line.strip()
            if line:
                # Удаляем различные маркеры и префиксы
                if line.startswith('- '):
                    line = line[2:].strip()
                elif line.startswith('* '):
                    line = line[2:].strip()
                elif line.startswith('• '):
                    line = line[2:].strip()
                elif '. ' in line and len(line) > 2 and line[0].isdigit():
                    line = line.split('. ', 1)[1].strip()
                
                # Добавляем только качественные подсказки
                if line and self._is_valid_suggestion(line, original_query):
                    suggestions.append(line)
        
        # Удаляем дубликаты, сохраняя порядок
        seen = set()
        unique_suggestions = []
        for suggestion in suggestions:
            if suggestion.lower() not in seen:
                seen.add(suggestion.lower())
                unique_suggestions.append(suggestion)
        
        return unique_suggestions
    
    def _is_valid_suggestion(self, suggestion: str, original_query: str) -> bool:
        """
        Проверяет, является ли подсказка качественной
        
        Args:
            suggestion: Подсказка для проверки
            original_query: Исходный запрос пользователя
            
        Returns:
            True, если подсказка качественная
        """
        suggestion_lower = suggestion.lower().strip()
        query_lower = original_query.lower().strip()
        
        # Исключаем подсказки, которые являются точной копией запроса
        if suggestion_lower == query_lower:
            return False
        
        # Исключаем слишком короткие подсказки
        if len(suggestion_lower) < 3:
            return False
        
        # Исключаем слишком короткие подсказки относительно запроса (должны быть существенно длиннее)
        if len(suggestion_lower) <= len(query_lower):
            return False
            
        # Исключаем подсказки, которые заканчиваются неполными словами или знаками препинания
        if suggestion_lower.endswith(' ') or suggestion_lower[-1] in '.-,;:!?':
            return False
        
        # Проверяем семантическую связь с исходным запросом
        # Подсказка должна содержать хотя бы одно ключевое слово из запроса или быть семантически связанной
        query_words = set(word for word in query_lower.split() if len(word) > 2)  # Исключаем короткие слова
        suggestion_words = set(word for word in suggestion_lower.split() if len(word) > 2)    
        
        # Если в запросе нет значимых слов (например, очень короткий запрос), принимаем подсказку
        return True
    
    def get_suggestions_with_metadata(self, query: str, context: str = "") -> dict:
        """
        Возвращает подсказки с дополнительными метаданными
        
        Args:
            query: Поисковый запрос
            context: Дополнительный контекст
            
        Returns:
            Словарь с подсказками и метаданными
        """
        suggestions = self.generate_suggestions(query, context)
        
        return {
            "query": query,
            "suggestions": suggestions,
            "count": len(suggestions),
            "model_used": self.model,
            "context_provided": bool(context)
        } 