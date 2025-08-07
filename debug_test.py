#!/usr/bin/env python3
"""
Отладочный скрипт для проверки работы валидации подсказок
"""

from suggestions_service import SuggestionsService

def test_query_debug(query: str):
    """Отладочное тестирование запроса"""
    print(f"\n🔍 Отладка запроса: '{query}'")
    print("=" * 50)
    
    service = SuggestionsService()
    
    # Генерируем подсказки
    suggestions = service.generate_suggestions(query)
    
    print(f"📊 Результат: {len(suggestions)} подсказок")
    
    if suggestions:
        print("💡 Подсказки:")
        for i, suggestion in enumerate(suggestions, 1):
            print(f"  {i}. {suggestion}")
    else:
        print("❌ Подсказки не получены")
        
        # Попробуем получить сырой ответ от OpenAI
        print("\n🔧 Отладка:")
        print("Проверяем сырой ответ от OpenAI...")
        
        # Создаем промпт
        prompt = service._create_prompt(query)
        print(f"Промпт: {prompt[:200]}...")
        
        # Запрос к OpenAI
        response = service.client.chat.completions.create(
            model=service.model,
            messages=[
                {"role": "system", "content": "Ты - помощник для генерации поисковых подсказок."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        raw_response = response.choices[0].message.content
        print(f"Сырой ответ: {raw_response}")
        
        # Проверяем парсинг
        parsed = service._parse_response(raw_response, query)
        print(f"После парсинга: {parsed}")

def main():
    """Основная функция"""
    test_queries = [
        "погда",
        "програм", 
        "как готов",
        "python"
    ]
    
    for query in test_queries:
        test_query_debug(query)

if __name__ == "__main__":
    main() 