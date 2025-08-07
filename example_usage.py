#!/usr/bin/env python3
"""
Пример использования сервиса поисковых подсказок
"""

import os
from suggestions_service import SuggestionsService

def main():
    """Демонстрация работы сервиса подсказок"""
    
    # Проверка наличия API ключа
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ Ошибка: Не установлена переменная окружения OPENAI_API_KEY")
        print("Создайте файл .env и добавьте в него:")
        print("")
        return
    
    try:
        # Инициализация сервиса
        print("🚀 Инициализация сервиса подсказок...")
        service = SuggestionsService()
        print("✅ Сервис успешно инициализирован")
        
        # Примеры запросов
        test_queries = [
            "как приготовить",
            "python программирование",
            "машинное обучение",
            "лучшие рестораны",
            "погода в"
        ]
        
        print("\n" + "="*60)
        print("📝 ДЕМОНСТРАЦИЯ РАБОТЫ СЕРВИСА ПОДСКАЗОК")
        print("="*60)
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n{i}. Запрос: '{query}'")
            print("-" * 40)
            
            # Генерация простых подсказок
            suggestions = service.generate_suggestions(query)
            
            if suggestions:
                for j, suggestion in enumerate(suggestions, 1):
                    print(f"   {j}. {suggestion}")
            else:
                print("   Подсказки не найдены")
        
        # Пример с контекстом
        print(f"\n" + "="*60)
        print("📝 ПРИМЕР С ДОПОЛНИТЕЛЬНЫМ КОНТЕКСТОМ")
        print("="*60)
        
        query_with_context = "рецепт"
        context = "итальянская кухня, быстрое приготовление"
        
        print(f"Запрос: '{query_with_context}'")
        print(f"Контекст: '{context}'")
        print("-" * 40)
        
        suggestions_with_context = service.generate_suggestions(query_with_context, context)
        
        if suggestions_with_context:
            for j, suggestion in enumerate(suggestions_with_context, 1):
                print(f"   {j}. {suggestion}")
        else:
            print("   Подсказки не найдены")
        
        # Пример с метаданными
        print(f"\n" + "="*60)
        print("📝 ПРИМЕР С МЕТАДАННЫМИ")
        print("="*60)
        
        metadata_result = service.get_suggestions_with_metadata("фильмы")
        
        print("Результат с метаданными:")
        print(f"   Запрос: {metadata_result['query']}")
        print(f"   Количество подсказок: {metadata_result['count']}")
        print(f"   Модель: {metadata_result['model_used']}")
        print(f"   Контекст предоставлен: {metadata_result['context_provided']}")
        print("   Подсказки:")
        
        for j, suggestion in enumerate(metadata_result['suggestions'], 1):
            print(f"      {j}. {suggestion}")
        
        print(f"\n✅ Демонстрация завершена успешно!")
        
    except Exception as e:
        print(f"❌ Ошибка при работе с сервисом: {str(e)}")

if __name__ == "__main__":
    main() 