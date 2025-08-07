#!/usr/bin/env python3
"""
Экспресс-тестирование отдельных поисковых запросов
Быстрая проверка качества подсказок для конкретного запроса
"""

import sys
import time
from suggestions_service import SuggestionsService
from relevance_evaluator import RelevanceEvaluator

def analyze_suggestions(query: str, suggestions: list) -> dict:
    """Быстрый анализ качества подсказок"""
    if not suggestions:
        return {
            "relevance": "❌ Нет подсказок",
            "correctness": "❌ Нет подсказок", 
            "completeness": "❌ Нет подсказок",
            "issues": ["Подсказки не сгенерированы"]
        }
    
    issues = []
    
    # Используем OpenAI для оценки релевантности (быстрая версия)
    try:
        evaluator = RelevanceEvaluator()
        evaluation_result = evaluator.evaluate_suggestions_relevance(query, suggestions)
        relevance_score = evaluation_result["summary"]["relevance_score"]
        
        # Добавляем детали оценки в issues
        for eval_item in evaluation_result["evaluations"]:
            if eval_item["relevance"] == "not_relevant":
                issues.append(f"❌ '{eval_item['suggestion']}' - {eval_item['reason']}")
            elif eval_item["relevance"] == "partially_relevant":
                issues.append(f"⚠️ '{eval_item['suggestion']}' - {eval_item['reason']}")
        
    except Exception as e:
        # Fallback к простой оценке
        print(f"   ⚠️  Используем базовую оценку релевантности: {str(e)}")
        query_lower = query.lower().strip()
        query_words = set(word for word in query_lower.split() if len(word) > 2)
        
        relevant_count = 0
        for suggestion in suggestions:
            suggestion_lower = suggestion.lower().strip()
            suggestion_words = set(word for word in suggestion_lower.split() if len(word) > 2)
            
            if (suggestion_lower.startswith(query_lower) or 
                (query_words and (query_words & suggestion_words))):
                relevant_count += 1
            else:
                issues.append(f"❌ '{suggestion}' - может быть не релевантна (базовая оценка)")
        
        relevance_score = relevant_count / len(suggestions) * 100
    
    # Проверка корректности
    correct_count = 0
    for suggestion in suggestions:
        if (len(suggestion.strip()) >= 3 and 
            not suggestion.strip().endswith(('.', '!', '?', ',')) and
            suggestion.strip()):
            correct_count += 1
        else:
            if len(suggestion.strip()) < 3:
                issues.append(f"Короткая: '{suggestion}'")
            if suggestion.strip().endswith(('.', '!', '?', ',')):
                issues.append(f"Знак препинания: '{suggestion}'")
    
    correctness_score = correct_count / len(suggestions) * 100
    
    # Проверка полноты
    unique_suggestions = list(set(s.lower() for s in suggestions))
    uniqueness_score = len(unique_suggestions) / len(suggestions) * 100
    
    if len(suggestions) < 5:
        issues.append(f"Мало подсказок: {len(suggestions)}/5")
    
    if len(unique_suggestions) < len(suggestions):
        issues.append(f"Есть дубликаты: {len(suggestions) - len(unique_suggestions)}")
    
    # Оценки
    relevance_grade = "✅ Отлично" if relevance_score >= 80 else "⚠️ Средне" if relevance_score >= 60 else "❌ Плохо"
    correctness_grade = "✅ Отлично" if correctness_score >= 90 else "⚠️ Средне" if correctness_score >= 70 else "❌ Плохо"
    completeness_grade = "✅ Отлично" if uniqueness_score >= 90 and len(suggestions) >= 5 else "⚠️ Средне" if uniqueness_score >= 70 else "❌ Плохо"
    
    return {
        "relevance": f"{relevance_grade} ({relevance_score:.0f}%)",
        "correctness": f"{correctness_grade} ({correctness_score:.0f}%)",
        "completeness": f"{completeness_grade} ({uniqueness_score:.0f}%)",
        "issues": issues
    }

def test_single_query(query: str):
    """Тестирует один запрос"""
    print(f"\n🔍 Тестирование запроса: '{query}'")
    print("=" * 50)
    
    try:
        service = SuggestionsService()
        
        start_time = time.time()
        suggestions = service.generate_suggestions(query)
        response_time = round((time.time() - start_time) * 1000, 2)
        
        print(f"⏱️  Время ответа: {response_time} мс")
        print(f"📊 Количество подсказок: {len(suggestions)}")
        
        if suggestions:
            print(f"\n💡 Подсказки:")
            for i, suggestion in enumerate(suggestions, 1):
                print(f"  {i}. {suggestion}")
        
        # Анализ качества
        analysis = analyze_suggestions(query, suggestions)
        
        print(f"\n📈 Анализ качества:")
        print(f"  Релевантность: {analysis['relevance']}")
        print(f"  Корректность: {analysis['correctness']}")
        print(f"  Полнота: {analysis['completeness']}")
        
        if analysis['issues']:
            print(f"\n⚠️  Проблемы:")
            for issue in analysis['issues']:
                print(f"  • {issue}")
        else:
            print(f"\n✅ Проблем не обнаружено!")
            
    except Exception as e:
        print(f"❌ Ошибка: {str(e)}")

def interactive_mode():
    """Интерактивный режим тестирования"""
    print("🚀 ЭКСПРЕСС-ТЕСТИРОВАНИЕ ПОИСКОВЫХ ПОДСКАЗОК")
    print("=" * 50)
    print("Введите поисковый запрос для тестирования")
    print("(или 'quit' для выхода)")
    
    while True:
        try:
            query = input("\n🔍 Запрос: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("👋 До свидания!")
                break
            
            if not query:
                print("⚠️  Пустой запрос. Попробуйте еще раз.")
                continue
            
            test_single_query(query)
            
        except KeyboardInterrupt:
            print("\n\n👋 До свидания!")
            break
        except Exception as e:
            print(f"❌ Ошибка: {str(e)}")

def main():
    """Основная функция"""
    if len(sys.argv) > 1:
        # Тестируем запрос из аргументов командной строки
        query = " ".join(sys.argv[1:])
        test_single_query(query)
    else:
        # Интерактивный режим
        interactive_mode()

if __name__ == "__main__":
    main() 