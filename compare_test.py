#!/usr/bin/env python3
"""
Сравнительное тестирование качества подсказок
Сравнение результатов с разными настройками
"""

import time
import json
from suggestions_service import SuggestionsService
from config import Config

def test_with_different_counts():
    """Тестирует качество с разным количеством подсказок"""
    print("🔬 СРАВНЕНИЕ КАЧЕСТВА С РАЗНЫМ КОЛИЧЕСТВОМ ПОДСКАЗОК")
    print("=" * 60)
    
    service = SuggestionsService()
    test_queries = ["python", "как приготовить", "машинное обучение"]
    
    # Сохраняем оригинальное значение
    original_max = service.max_suggestions
    
    results = {}
    
    for count in [3, 5, 7, 10]:
        print(f"\n📊 Тестирование с {count} подсказками:")
        service.max_suggestions = count
        
        query_results = []
        total_time = 0
        
        for query in test_queries:
            start_time = time.time()
            suggestions = service.generate_suggestions(query)
            response_time = time.time() - start_time
            total_time += response_time
            
            # Анализ качества
            unique_count = len(set(s.lower() for s in suggestions))
            relevance_score = sum(1 for s in suggestions if query.lower() in s.lower()) / len(suggestions) * 100 if suggestions else 0
            
            query_results.append({
                "query": query,
                "suggestions_count": len(suggestions),
                "unique_count": unique_count,
                "relevance_score": relevance_score,
                "response_time": round(response_time * 1000, 2)
            })
            
            print(f"  '{query}': {len(suggestions)} подсказок, {unique_count} уникальных, {relevance_score:.0f}% релевантных")
        
        avg_response_time = total_time / len(test_queries) * 1000
        avg_relevance = sum(r["relevance_score"] for r in query_results) / len(query_results)
        
        results[count] = {
            "avg_response_time": round(avg_response_time, 2),
            "avg_relevance": round(avg_relevance, 1),
            "query_results": query_results
        }
        
        print(f"  Среднее время: {avg_response_time:.1f} мс, средняя релевантность: {avg_relevance:.1f}%")
    
    # Восстанавливаем оригинальное значение
    service.max_suggestions = original_max
    
    # Рекомендации
    print(f"\n🎯 РЕКОМЕНДАЦИИ:")
    best_count = max(results.keys(), key=lambda k: results[k]["avg_relevance"])
    fastest_count = min(results.keys(), key=lambda k: results[k]["avg_response_time"])
    
    print(f"  Лучшее качество: {best_count} подсказок ({results[best_count]['avg_relevance']}% релевантности)")
    print(f"  Самый быстрый: {fastest_count} подсказок ({results[fastest_count]['avg_response_time']} мс)")
    
    return results

def test_edge_cases():
    """Тестирует граничные случаи"""
    print("\n🧪 ТЕСТИРОВАНИЕ ГРАНИЧНЫХ СЛУЧАЕВ")
    print("=" * 60)
    
    service = SuggestionsService()
    
    edge_cases = [
        # Очень короткие запросы
        ("а", "Одна буква"),
        ("ко", "Две буквы"),
        
        # Специальные символы
        ("python-", "С дефисом"),
        ("c++", "С плюсами"),
        ("что?", "С вопросом"),
        
        # Числа
        ("2024", "Только цифры"),
        ("python 3", "С числом"),
        
        # Смешанные языки
        ("hello мир", "Смешанные языки"),
        
        # Очень длинные запросы
        ("как правильно приготовить вкусную домашнюю пиццу с сыром", "Длинный запрос"),
        
        # Повторяющиеся слова
        ("python python", "Повторы"),
        
        # Пустые и пробелы
        ("   ", "Только пробелы"),
        ("", "Пустой запрос")
    ]
    
    results = []
    
    for query, description in edge_cases:
        print(f"\n🔍 {description}: '{query}'")
        
        try:
            start_time = time.time()
            suggestions = service.generate_suggestions(query)
            response_time = round((time.time() - start_time) * 1000, 2)
            
            if suggestions:
                print(f"  ✅ {len(suggestions)} подсказок за {response_time} мс")
                for i, suggestion in enumerate(suggestions[:3], 1):  # Показываем только первые 3
                    print(f"    {i}. {suggestion}")
                if len(suggestions) > 3:
                    print(f"    ... и еще {len(suggestions) - 3}")
            else:
                print(f"  ❌ Подсказки не получены ({response_time} мс)")
            
            results.append({
                "query": query,
                "description": description,
                "suggestions_count": len(suggestions),
                "response_time": response_time,
                "success": len(suggestions) > 0
            })
            
        except Exception as e:
            print(f"  💥 Ошибка: {str(e)}")
            results.append({
                "query": query,
                "description": description,
                "suggestions_count": 0,
                "response_time": 0,
                "success": False,
                "error": str(e)
            })
    
    # Статистика
    successful = sum(1 for r in results if r["success"])
    total = len(results)
    success_rate = successful / total * 100
    
    print(f"\n📊 Статистика граничных случаев:")
    print(f"  Успешных: {successful}/{total} ({success_rate:.1f}%)")
    
    failed_cases = [r for r in results if not r["success"]]
    if failed_cases:
        print(f"  Проблемные случаи:")
        for case in failed_cases:
            print(f"    • {case['description']}: '{case['query']}'")
    
    return results

def run_comparative_test():
    """Запускает полное сравнительное тестирование"""
    print("🚀 СРАВНИТЕЛЬНОЕ ТЕСТИРОВАНИЕ КАЧЕСТВА")
    print("=" * 60)
    
    all_results = {}
    
    # Тест с разным количеством подсказок
    count_results = test_with_different_counts()
    all_results["count_comparison"] = count_results
    
    # Тест граничных случаев
    edge_results = test_edge_cases()
    all_results["edge_cases"] = edge_results
    
    # Сохранение результатов
    with open("comparative_test_results.json", "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 Результаты сохранены в comparative_test_results.json")
    
    return all_results

if __name__ == "__main__":
    try:
        run_comparative_test()
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {str(e)}") 