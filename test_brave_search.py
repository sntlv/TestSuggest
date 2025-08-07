#!/usr/bin/env python3
"""
Тестирование Brave Search API
"""

import time
from brave_search_service import BraveSearchService

def test_brave_search():
    """Тестирование основных функций Brave Search API"""
    
    print('🔍 ТЕСТИРОВАНИЕ BRAVE SEARCH API')
    print('=' * 60)
    
    try:
        # Инициализация сервиса
        brave_service = BraveSearchService()
        print('✅ Сервис Brave Search инициализирован')
        print(f'🔑 API ключ: {brave_service.api_key[:10]}...')
        print()
        
        # Тестовые запросы
        test_queries = [
            "python programming",
            "artificial intelligence",
            "machine learning tutorial", 
            "best restaurants Moscow",
            "weather forecast"
        ]
        
        for i, query in enumerate(test_queries, 1):
            print(f"{i}. Поиск: '{query}'")
            print("-" * 50)
            
            try:
                # Измеряем время выполнения
                start_time = time.time()
                result = brave_service.search(query, count=3)
                end_time = time.time()
                
                total_time = round((end_time - start_time) * 1000, 2)
                
                if result["success"]:
                    print(f"✅ Успешно! Найдено {result['total_results']} результатов")
                    print(f"⚡ Время: {total_time} мс (API: {result['response_time_ms']} мс)")
                    print(f"🌐 Источник: {result['source']}")
                    
                    # Показываем первые результаты
                    for j, search_result in enumerate(result["results"][:2], 1):
                        print(f"   {j}. {search_result['title']}")
                        print(f"      URL: {search_result['url']}")
                        print(f"      Описание: {search_result['description'][:100]}...")
                        print()
                else:
                    print(f"❌ Ошибка: {result.get('error', 'Неизвестная ошибка')}")
                    print(f"⚡ Время: {total_time} мс")
                
            except Exception as e:
                print(f"❌ Исключение: {str(e)}")
            
            print()
            time.sleep(1)  # Пауза между запросами
        
        # Тест с метаданными
        print("📊 ТЕСТ С РАСШИРЕННЫМИ МЕТАДАННЫМИ")
        print("-" * 50)
        
        metadata_result = brave_service.search_with_metadata("OpenAI GPT", count=5)
        
        if metadata_result["success"]:
            print(f"✅ Успешно!")
            print(f"📈 Провайдер: {metadata_result.get('api_provider', 'N/A')}")
            print(f"🔢 Версия API: {metadata_result.get('api_version', 'N/A')}")
            print(f"📝 Тип поиска: {metadata_result.get('search_type', 'N/A')}")
            print(f"💡 Поддержка подсказок: {metadata_result.get('has_suggestions', 'N/A')}")
            print(f"🎯 Максимум результатов: {metadata_result.get('max_results', 'N/A')}")
            print(f"📊 Найдено: {metadata_result['total_results']} результатов")
        else:
            print(f"❌ Ошибка метаданных: {metadata_result.get('error', 'N/A')}")
        
        print(f"\n✅ Тестирование Brave Search API завершено!")
        
    except Exception as e:
        print(f"❌ Критическая ошибка: {str(e)}")

def test_edge_cases():
    """Тестирование крайних случаев"""
    
    print('\n⚠️  ТЕСТИРОВАНИЕ КРАЙНИХ СЛУЧАЕВ')
    print('=' * 60)
    
    brave_service = BraveSearchService()
    
    edge_cases = [
        "",  # Пустой запрос
        "a",  # Очень короткий запрос
        "очень длинный запрос на русском языке который содержит много слов",  # Длинный запрос
        "!@#$%^&*()",  # Специальные символы
        "python" * 50,  # Очень длинный повторяющийся запрос
    ]
    
    for i, query in enumerate(edge_cases, 1):
        print(f"{i}. Тест: '{query[:50]}{'...' if len(query) > 50 else ''}'")
        
        try:
            result = brave_service.search(query, count=2)
            
            if result["success"]:
                print(f"   ✅ Успешно: {result['total_results']} результатов")
            else:
                print(f"   ❌ Ошибка: {result.get('error', 'N/A')}")
                
        except Exception as e:
            print(f"   ❌ Исключение: {str(e)}")
        
        print()

if __name__ == "__main__":
    test_brave_search()
    test_edge_cases() 