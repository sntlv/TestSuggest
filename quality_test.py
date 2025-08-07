#!/usr/bin/env python3
"""
Система быстрого тестирования качества поисковых подсказок
Проверяет релевантность, корректность и полноту подсказок
"""

import time
import json
from typing import List, Dict, Tuple
from suggestions_service import SuggestionsService
from relevance_evaluator import RelevanceEvaluator
from config import Config

class QualityTester:
    """Тестер качества поисковых подсказок"""
    
    def __init__(self):
        """Инициализация тестера"""
        self.service = SuggestionsService()
        self.evaluator = RelevanceEvaluator()
        self.results = []
        
    def test_relevance(self, query: str, suggestions: List[str]) -> Dict:
        """Тестирует релевантность подсказок через OpenAI API"""
        print(f"   🤖 Оценка релевантности через OpenAI...")
        
        try:
            # Используем OpenAI для оценки релевантности
            evaluation_result = self.evaluator.evaluate_suggestions_relevance(query, suggestions)
            
            # Формируем issues на основе оценок
            issues = []
            for eval_item in evaluation_result["evaluations"]:
                if eval_item["relevance"] == "not_relevant":
                    issues.append(f"Подсказка '{eval_item['suggestion']}' не релевантна: {eval_item['reason']}")
                elif eval_item["relevance"] == "partially_relevant":
                    issues.append(f"Подсказка '{eval_item['suggestion']}' частично релевантна: {eval_item['reason']}")
            
            # Формируем детали
            summary = evaluation_result["summary"]
            details = f"Полностью: {summary['fully_relevant']}, Частично: {summary['partially_relevant']}, Не релевантны: {summary['not_relevant']}"
            
            return {
                "score": evaluation_result["summary"]["relevance_score"],
                "issues": issues,
                "details": details,
                "ai_evaluation": evaluation_result  # Сохраняем полную оценку для анализа
            }
            
        except Exception as e:
            print(f"   ⚠️  Ошибка оценки через OpenAI, используем базовую оценку: {str(e)}")
            # Fallback к простой оценке
            return self._fallback_relevance_test(query, suggestions)
    
    def _fallback_relevance_test(self, query: str, suggestions: List[str]) -> Dict:
        """Базовая оценка релевантности в случае ошибки OpenAI"""
        score = 0
        issues = []
        
        query_lower = query.lower().strip()
        query_words = set(word for word in query_lower.split() if len(word) > 2)
        
        for suggestion in suggestions:
            suggestion_lower = suggestion.lower().strip()
            suggestion_words = set(word for word in suggestion_lower.split() if len(word) > 2)
            
            if suggestion_lower.startswith(query_lower):
                score += 3
            elif query_words and (query_words & suggestion_words):
                score += 2
            else:
                score += 1
                issues.append(f"Подсказка '{suggestion}' может быть не релевантна (базовая оценка)")
        
        max_score = len(suggestions) * 3
        relevance_score = (score / max_score * 100) if max_score > 0 else 0
        
        return {
            "score": round(relevance_score, 1),
            "issues": issues,
            "details": f"{score}/{max_score} баллов (базовая оценка)"
        }
    
    def test_correctness(self, suggestions: List[str]) -> Dict:
        """Тестирует корректность подсказок"""
        score = 0
        issues = []
        
        for suggestion in suggestions:
            # Проверка длины
            if len(suggestion.strip()) < 3:
                issues.append(f"Слишком короткая подсказка: '{suggestion}'")
                continue
            
            # Проверка на пустые строки
            if not suggestion.strip():
                issues.append("Пустая подсказка")
                continue
            
            # Проверка на корректное окончание
            if suggestion.strip().endswith(('.', '!', '?', ',')):
                issues.append(f"Подсказка заканчивается знаком препинания: '{suggestion}'")
                continue
            
            # Проверка на повторяющиеся слова
            words = suggestion.lower().split()
            if len(words) != len(set(words)) and len(words) > 1:
                issues.append(f"Повторяющиеся слова в подсказке: '{suggestion}'")
                continue
            
            score += 1
        
        max_score = len(suggestions)
        correctness_score = (score / max_score * 100) if max_score > 0 else 0
        
        return {
            "score": round(correctness_score, 1),
            "issues": issues,
            "details": f"{score}/{max_score} корректных подсказок"
        }
    
    def test_completeness(self, query: str, suggestions: List[str]) -> Dict:
        """Тестирует полноту подсказок"""
        score = 0
        issues = []
        
        expected_count = Config.MAX_SUGGESTIONS
        actual_count = len(suggestions)
        
        # Проверка количества
        if actual_count == 0:
            issues.append("Не получено ни одной подсказки")
            return {"score": 0, "issues": issues, "details": "0 подсказок получено"}
        
        if actual_count < expected_count:
            issues.append(f"Получено {actual_count} подсказок из {expected_count} ожидаемых")
        
        # Проверка уникальности
        unique_suggestions = list(set(s.lower() for s in suggestions))
        if len(unique_suggestions) < len(suggestions):
            duplicates = len(suggestions) - len(unique_suggestions)
            issues.append(f"Найдено {duplicates} дублирующихся подсказок")
        
        # Проверка разнообразия (разные начальные слова)
        first_words = [s.split()[0].lower() if s.split() else "" for s in suggestions]
        unique_first_words = len(set(first_words))
        diversity_score = unique_first_words / len(suggestions) if suggestions else 0
        
        if diversity_score < 0.5:
            issues.append(f"Низкое разнообразие подсказок (разных начальных слов: {unique_first_words})")
        
        # Итоговый балл полноты
        quantity_score = min(actual_count / expected_count, 1.0) * 50
        uniqueness_score = len(unique_suggestions) / len(suggestions) * 25 if suggestions else 0
        diversity_score_weighted = diversity_score * 25
        
        total_score = quantity_score + uniqueness_score + diversity_score_weighted
        
        return {
            "score": round(total_score, 1),
            "issues": issues,
            "details": f"{actual_count} подсказок, {len(unique_suggestions)} уникальных, {unique_first_words} разных начальных слов"
        }
    
    def test_query(self, query: str) -> Dict:
        """Тестирует качество подсказок для одного запроса"""
        print(f"\n🔍 Тестирование запроса: '{query}'")
        
        start_time = time.time()
        suggestions = self.service.generate_suggestions(query)
        response_time = round((time.time() - start_time) * 1000, 2)
        
        print(f"   Получено подсказок: {len(suggestions)}")
        print(f"   Время ответа: {response_time} мс")
        
        if not suggestions:
            return {
                "query": query,
                "suggestions": [],
                "response_time_ms": response_time,
                "relevance": {"score": 0, "issues": ["Нет подсказок"], "details": "0/0"},
                "correctness": {"score": 0, "issues": ["Нет подсказок"], "details": "0/0"},
                "completeness": {"score": 0, "issues": ["Нет подсказок"], "details": "0 подсказок"},
                "overall_score": 0,
                "grade": "F"
            }
        
        # Выводим подсказки
        for i, suggestion in enumerate(suggestions, 1):
            print(f"   {i}. {suggestion}")
        
        # Тестируем качество
        relevance = self.test_relevance(query, suggestions)
        correctness = self.test_correctness(suggestions)
        completeness = self.test_completeness(query, suggestions)
        
        # Вычисляем общий балл
        overall_score = (relevance["score"] * 0.4 + 
                        correctness["score"] * 0.3 + 
                        completeness["score"] * 0.3)
        
        # Определяем оценку
        if overall_score >= 90:
            grade = "A+"
        elif overall_score >= 80:
            grade = "A"
        elif overall_score >= 70:
            grade = "B"
        elif overall_score >= 60:
            grade = "C"
        elif overall_score >= 50:
            grade = "D"
        else:
            grade = "F"
        
        result = {
            "query": query,
            "suggestions": suggestions,
            "response_time_ms": response_time,
            "relevance": relevance,
            "correctness": correctness,
            "completeness": completeness,
            "overall_score": round(overall_score, 1),
            "grade": grade
        }
        
        # Выводим результаты
        print(f"   📊 Релевантность: {relevance['score']}%")
        print(f"   ✅ Корректность: {correctness['score']}%")
        print(f"   📈 Полнота: {completeness['score']}%")
        print(f"   🎯 Общий балл: {overall_score:.1f}% ({grade})")
        
        if relevance["issues"] or correctness["issues"] or completeness["issues"]:
            print("   ⚠️  Проблемы:")
            for issue in relevance["issues"] + correctness["issues"] + completeness["issues"]:
                print(f"      • {issue}")
        
        return result
    
    def run_quick_test(self) -> Dict:
        """Запускает быстрый тест качества"""
        print("🚀 БЫСТРЫЙ ТЕСТ КАЧЕСТВА ПОИСКОВЫХ ПОДСКАЗОК")
        print("=" * 60)
        
        # Набор тестовых запросов для разных категорий
        test_queries = [
            # Простые запросы
            "как",
            "что такое",
            "где купить",
            
            # Частичные слова
            "програм",
            "готов",
            "путеше",
            
            # Технические термины
            "python",
            "машинное обучение",
            "веб разработка",
            
            # Повседневные запросы
            "рецепт",
            "погода",
            "фильм",
            
            # Длинные запросы
            "как приготовить вкусный",
            "лучшие способы изучения"
        ]
        
        start_time = time.time()
        results = []
        
        for query in test_queries:
            result = self.test_query(query)
            results.append(result)
        
        total_time = time.time() - start_time
        
        # Анализ результатов
        scores = [r["overall_score"] for r in results]
        avg_score = sum(scores) / len(scores) if scores else 0
        
        grades = [r["grade"] for r in results]
        grade_counts = {grade: grades.count(grade) for grade in set(grades)}
        
        response_times = [r["response_time_ms"] for r in results]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        # Итоговый отчет
        print("\n" + "=" * 60)
        print("📋 ИТОГОВЫЙ ОТЧЕТ")
        print("=" * 60)
        print(f"Протестировано запросов: {len(test_queries)}")
        print(f"Общее время тестирования: {total_time:.1f} сек")
        print(f"Средний балл качества: {avg_score:.1f}%")
        print(f"Среднее время ответа: {avg_response_time:.1f} мс")
        
        print(f"\nРаспределение оценок:")
        for grade, count in sorted(grade_counts.items()):
            print(f"  {grade}: {count} запросов")
        
        # Самые проблемные запросы
        worst_results = sorted(results, key=lambda x: x["overall_score"])[:3]
        print(f"\n⚠️  Запросы с низким качеством:")
        for result in worst_results:
            print(f"  '{result['query']}': {result['overall_score']}% ({result['grade']})")
        
        # Самые быстрые результаты
        best_results = sorted(results, key=lambda x: x["overall_score"], reverse=True)[:3]
        print(f"\n✅ Лучшие результаты:")
        for result in best_results:
            print(f"  '{result['query']}': {result['overall_score']}% ({result['grade']})")
        
        summary = {
            "total_queries": len(test_queries),
            "total_time_seconds": round(total_time, 1),
            "average_score": round(avg_score, 1),
            "average_response_time_ms": round(avg_response_time, 1),
            "grade_distribution": grade_counts,
            "worst_queries": [(r["query"], r["overall_score"]) for r in worst_results],
            "best_queries": [(r["query"], r["overall_score"]) for r in best_results],
            "detailed_results": results
        }
        
        return summary

def main():
    """Основная функция для запуска тестов"""
    try:
        tester = QualityTester()
        
        # Запускаем быстрый тест
        summary = tester.run_quick_test()
        
        # Сохраняем результаты в файл
        with open("quality_test_results.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 Подробные результаты сохранены в quality_test_results.json")
        
        # Рекомендации
        avg_score = summary["average_score"]
        print(f"\n🎯 РЕКОМЕНДАЦИИ:")
        
        if avg_score >= 80:
            print("✅ Отличное качество подсказок! Система работает хорошо.")
        elif avg_score >= 60:
            print("⚠️  Качество подсказок среднее. Рекомендуется:")
            print("   • Улучшить промпт для OpenAI")
            print("   • Добавить больше контекста в запросы")
        else:
            print("❌ Низкое качество подсказок. Необходимо:")
            print("   • Пересмотреть алгоритм генерации")
            print("   • Улучшить фильтрацию результатов")
            print("   • Проверить настройки модели OpenAI")
        
        if summary["average_response_time_ms"] > 2000:
            print("   • Оптимизировать скорость ответа (сейчас > 2 сек)")
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {str(e)}")

if __name__ == "__main__":
    main() 