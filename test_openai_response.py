#!/usr/bin/env python3
"""
Тестирование ответов OpenAI API для отладки генерации подсказок
"""

import json
from suggestions_service import SuggestionsService

def test_openai_responses():
    """Тестирование детальных ответов от OpenAI"""
    
    print('🔍 АНАЛИЗ ОТВЕТОВ OPENAI API')
    print('=' * 60)
    
    try:
        service = SuggestionsService()
        print('✅ Сервис инициализирован успешно\n')
        
        # Тестовые запросы
        test_queries = [
            "как приготовить",
            "python программирование", 
            "фильмы",
            "погода в",
            "лучшие рестораны"
        ]
        
        for i, query in enumerate(test_queries, 1):
            print(f"{i}. Тестируем запрос: '{query}'")
            print("-" * 50)
            
            try:
                # Создаем промпт вручную для проверки
                prompt = service._create_prompt(query)
                print(f"📝 Промпт:\n{prompt}\n")
                
                # Делаем запрос к OpenAI
                response = service.client.chat.completions.create(
                    model=service.model,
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
                    max_tokens=200,
                    temperature=0.7,
                    n=1
                )
                
                # Выводим сырой ответ
                raw_response = response.choices[0].message.content
                print(f"🤖 Сырой ответ от OpenAI:\n'{raw_response}'\n")
                
                # Парсим ответ
                parsed_suggestions = service._parse_response(raw_response)
                print(f"📋 Распарсенные подсказки ({len(parsed_suggestions)}):")
                for j, suggestion in enumerate(parsed_suggestions, 1):
                    print(f"   {j}. '{suggestion}'")
                
                # Финальный результат через основную функцию
                final_suggestions = service.generate_suggestions(query)
                print(f"🎯 Финальный результат ({len(final_suggestions)}):")
                for j, suggestion in enumerate(final_suggestions, 1):
                    print(f"   {j}. '{suggestion}'")
                
                print("\n" + "="*60 + "\n")
                
            except Exception as e:
                print(f"❌ Ошибка при обработке запроса '{query}': {str(e)}\n")
                
    except Exception as e:
        print(f"❌ Ошибка инициализации сервиса: {str(e)}")

def test_parsing_logic():
    """Тестирование логики парсинга ответов"""
    
    print('🧪 ТЕСТИРОВАНИЕ ЛОГИКИ ПАРСИНГА')
    print('=' * 60)
    
    service = SuggestionsService()
    
    # Тестовые ответы в разных форматах
    test_responses = [
        "как приготовить пасту\nкак приготовить борщ\nкак приготовить пиццу",
        "1. как приготовить пасту\n2. как приготовить борщ\n3. как приготовить пиццу",
        "- как приготовить пасту\n- как приготовить борщ\n- как приготовить пиццу",
        "* как приготовить пасту\n* как приготовить борщ\n* как приготовить пиццу",
        "",
        "Одна строка без переносов",
        "\n\n\n",
        "1. Первая подсказка\n\n2. Вторая подсказка\n3. Третья подсказка"
    ]
    
    for i, response in enumerate(test_responses, 1):
        print(f"{i}. Тестовый ответ: '{response}'")
        parsed = service._parse_response(response)
        print(f"   Результат парсинга: {parsed}")
        print(f"   Количество: {len(parsed)}\n")

if __name__ == "__main__":
    test_openai_responses()
    print("\n" + "🔄" * 20 + "\n")
    test_parsing_logic() 