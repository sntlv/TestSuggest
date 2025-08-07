#!/usr/bin/env python3
"""
Тестирование работы сервиса с частичными словами
"""

from suggestions_service import SuggestionsService

def test_partial_words():
    """Тестирование подсказок для частичных слов"""
    
    print('🔤 ТЕСТИРОВАНИЕ ЧАСТИЧНЫХ СЛОВ')
    print('=' * 60)
    
    try:
        service = SuggestionsService()
        print('✅ Сервис инициализирован успешно\n')
        
        # Тестовые запросы с частичными словами
        partial_queries = [
            # Частичные слова на русском
            "как приго",
            "python прогр", 
            "машин",
            "рест",
            "пог",
            "фил",
            
            # Частичные слова на английском
            "programm",
            "restaur",
            "weath",
            "mov",
            
            # Очень короткие запросы
            "пр",
            "ма",
            "фи",
            
            # Запросы с опечатками
            "как пригатовить",
            "питон программирование",
            "лучшие ресторны"
        ]
        
        for i, query in enumerate(partial_queries, 1):
            print(f"{i}. Запрос: '{query}' (длина: {len(query)})")
            print("-" * 50)
            
            try:
                # Получаем подсказки
                suggestions = service.generate_suggestions(query)
                
                if suggestions:
                    print(f"✅ Найдено {len(suggestions)} подсказок:")
                    for j, suggestion in enumerate(suggestions, 1):
                        print(f"   {j}. {suggestion}")
                else:
                    print("❌ Подсказки не найдены")
                
                # Проверяем с метаданными
                metadata_result = service.get_suggestions_with_metadata(query)
                print(f"📊 Метаданные: модель={metadata_result['model_used']}, количество={metadata_result['count']}")
                
            except Exception as e:
                print(f"❌ Ошибка: {str(e)}")
            
            print()
        
    except Exception as e:
        print(f"❌ Ошибка инициализации: {str(e)}")

def test_partial_with_context():
    """Тестирование частичных слов с контекстом"""
    
    print('🎯 ТЕСТИРОВАНИЕ ЧАСТИЧНЫХ СЛОВ С КОНТЕКСТОМ')
    print('=' * 60)
    
    try:
        service = SuggestionsService()
        
        test_cases = [
            {
                "query": "рец",
                "context": "итальянская кухня",
                "description": "Частичное слово 'рецепт' с контекстом кухни"
            },
            {
                "query": "python прогр",
                "context": "для начинающих, обучение",
                "description": "Частичное 'программирование' с контекстом обучения"
            },
            {
                "query": "лучш",
                "context": "рестораны Москвы, высокий рейтинг",
                "description": "Частичное 'лучшие' с контекстом ресторанов"
            },
            {
                "query": "пог",
                "context": "завтра, Санкт-Петербург",
                "description": "Частичное 'погода' с контекстом места и времени"
            }
        ]
        
        for i, case in enumerate(test_cases, 1):
            print(f"{i}. {case['description']}")
            print(f"   Запрос: '{case['query']}'")
            print(f"   Контекст: '{case['context']}'")
            print("-" * 50)
            
            try:
                suggestions = service.generate_suggestions(case['query'], case['context'])
                
                if suggestions:
                    print(f"✅ Найдено {len(suggestions)} подсказок с контекстом:")
                    for j, suggestion in enumerate(suggestions, 1):
                        print(f"   {j}. {suggestion}")
                else:
                    print("❌ Подсказки не найдены")
                
                # Сравнение без контекста
                suggestions_no_context = service.generate_suggestions(case['query'])
                print(f"📋 Без контекста: {len(suggestions_no_context)} подсказок")
                
            except Exception as e:
                print(f"❌ Ошибка: {str(e)}")
            
            print()
            
    except Exception as e:
        print(f"❌ Ошибка инициализации: {str(e)}")

def test_edge_cases():
    """Тестирование крайних случаев"""
    
    print('⚠️  ТЕСТИРОВАНИЕ КРАЙНИХ СЛУЧАЕВ')
    print('=' * 60)
    
    try:
        service = SuggestionsService()
        
        edge_cases = [
            "",  # Пустой запрос
            " ",  # Пробел
            "а",  # Одна буква
            "12",  # Цифры
            "!@#",  # Специальные символы
            "очень длинный запрос который содержит много слов и может быть проблемным для обработки",
            "ё",  # Специальная буква
            "café",  # С диакритикой
            "test тест",  # Смешанные языки
        ]
        
        for i, query in enumerate(edge_cases, 1):
            print(f"{i}. Запрос: '{query}' (длина: {len(query)})")
            
            try:
                suggestions = service.generate_suggestions(query)
                print(f"   Результат: {len(suggestions)} подсказок")
                if suggestions:
                    print(f"   Первая: '{suggestions[0]}'")
                    
            except Exception as e:
                print(f"   Ошибка: {str(e)}")
            
            print()
            
    except Exception as e:
        print(f"❌ Ошибка инициализации: {str(e)}")

if __name__ == "__main__":
    test_partial_words()
    print("\n" + "🔄" * 20 + "\n")
    test_partial_with_context()
    print("\n" + "🔄" * 20 + "\n")
    test_edge_cases() 