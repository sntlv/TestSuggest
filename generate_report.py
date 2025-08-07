#!/usr/bin/env python3
"""
Генератор итогового отчета о качестве поисковых подсказок
Анализирует результаты всех тестов и создает сводный отчет
"""

import json
import os
from datetime import datetime

def load_test_results():
    """Загружает результаты всех тестов"""
    results = {}
    
    # Основные результаты качества
    if os.path.exists("quality_test_results.json"):
        with open("quality_test_results.json", "r", encoding="utf-8") as f:
            results["quality"] = json.load(f)
    
    # Сравнительные результаты
    if os.path.exists("comparative_test_results.json"):
        with open("comparative_test_results.json", "r", encoding="utf-8") as f:
            results["comparative"] = json.load(f)
    
    return results

def generate_summary_report(results):
    """Генерирует сводный отчет"""
    report = []
    report.append("=" * 80)
    report.append("📊 ИТОГОВЫЙ ОТЧЕТ О КАЧЕСТВЕ ПОИСКОВЫХ ПОДСКАЗОК")
    report.append("=" * 80)
    report.append(f"Дата генерации: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("")
    
    if "quality" in results:
        quality = results["quality"]
        report.append("🎯 ОСНОВНЫЕ РЕЗУЛЬТАТЫ:")
        report.append(f"  • Протестировано запросов: {quality['total_queries']}")
        report.append(f"  • Средний балл качества: {quality['average_score']}%")
        report.append(f"  • Среднее время ответа: {quality['average_response_time_ms']} мс")
        report.append(f"  • Общее время тестирования: {quality['total_time_seconds']} сек")
        report.append("")
        
        report.append("📈 РАСПРЕДЕЛЕНИЕ ОЦЕНОК:")
        for grade, count in quality['grade_distribution'].items():
            report.append(f"  • {grade}: {count} запросов")
        report.append("")
        
        report.append("✅ ЛУЧШИЕ РЕЗУЛЬТАТЫ:")
        for query, score in quality['best_queries']:
            report.append(f"  • '{query}': {score}%")
        report.append("")
        
        if quality['worst_queries']:
            report.append("⚠️  ЗАПРОСЫ С НИЗКИМ КАЧЕСТВОМ:")
            for query, score in quality['worst_queries']:
                report.append(f"  • '{query}': {score}%")
            report.append("")
    
    if "comparative" in results:
        comp = results["comparative"]
        
        if "count_comparison" in comp:
            report.append("🔬 СРАВНЕНИЕ ПО КОЛИЧЕСТВУ ПОДСКАЗОК:")
            count_comp = comp["count_comparison"]
            
            best_quality = max(count_comp.keys(), key=lambda k: count_comp[k]["avg_relevance"])
            fastest = min(count_comp.keys(), key=lambda k: count_comp[k]["avg_response_time"])
            
            report.append(f"  • Лучшее качество: {best_quality} подсказок ({count_comp[best_quality]['avg_relevance']}% релевантности)")
            report.append(f"  • Самый быстрый: {fastest} подсказок ({count_comp[fastest]['avg_response_time']} мс)")
            report.append("")
            
            report.append("  Подробная статистика:")
            for count, data in count_comp.items():
                report.append(f"    {count} подсказок: {data['avg_relevance']}% качество, {data['avg_response_time']} мс")
            report.append("")
        
        if "edge_cases" in comp:
            edge_cases = comp["edge_cases"]
            successful = sum(1 for case in edge_cases if case["success"])
            total = len(edge_cases)
            success_rate = successful / total * 100
            
            report.append("🧪 ГРАНИЧНЫЕ СЛУЧАИ:")
            report.append(f"  • Успешно обработано: {successful}/{total} ({success_rate:.1f}%)")
            
            failed_cases = [case for case in edge_cases if not case["success"]]
            if failed_cases:
                report.append("  • Проблемные случаи:")
                for case in failed_cases:
                    report.append(f"    - {case['description']}: '{case['query']}'")
            report.append("")
    
    # Рекомендации
    report.append("🎯 РЕКОМЕНДАЦИИ:")
    
    if "quality" in results:
        avg_score = results["quality"]["average_score"]
        avg_time = results["quality"]["average_response_time_ms"]
        
        if avg_score >= 90:
            report.append("  ✅ Отличное качество подсказок!")
            report.append("  • Система работает на высоком уровне")
            report.append("  • Можно использовать в продакшене")
        elif avg_score >= 80:
            report.append("  ✅ Хорошее качество подсказок")
            report.append("  • Система готова к использованию")
            report.append("  • Рекомендуется мониторинг качества")
        elif avg_score >= 70:
            report.append("  ⚠️  Среднее качество подсказок")
            report.append("  • Требуется улучшение промптов")
            report.append("  • Рекомендуется A/B тестирование")
        else:
            report.append("  ❌ Низкое качество подсказок")
            report.append("  • Необходима серьезная доработка")
            report.append("  • Пересмотреть алгоритм генерации")
        
        if avg_time > 2000:
            report.append("  ⚠️  Время ответа превышает 2 секунды")
            report.append("  • Рекомендуется оптимизация производительности")
            report.append("  • Рассмотреть кэширование популярных запросов")
        elif avg_time > 1000:
            report.append("  ✅ Приемлемое время ответа (1-2 сек)")
        else:
            report.append("  ✅ Отличное время ответа (<1 сек)")
    
    if "comparative" in results and "count_comparison" in results["comparative"]:
        count_comp = results["comparative"]["count_comparison"]
        best_count = max(count_comp.keys(), key=lambda k: count_comp[k]["avg_relevance"])
        report.append(f"  • Рекомендуемое количество подсказок: {best_count}")
    
    if "comparative" in results and "edge_cases" in results["comparative"]:
        edge_cases = results["comparative"]["edge_cases"]
        failed_cases = [case for case in edge_cases if not case["success"]]
        if failed_cases:
            report.append("  • Необходимо улучшить обработку:")
            for case in failed_cases[:3]:  # Показываем только первые 3
                report.append(f"    - {case['description']}")
    
    report.append("")
    report.append("=" * 80)
    report.append("Отчет создан автоматически системой тестирования качества")
    report.append("=" * 80)
    
    return "\n".join(report)

def main():
    """Основная функция"""
    print("📊 Генерация итогового отчета о качестве...")
    
    try:
        # Загружаем результаты
        results = load_test_results()
        
        if not results:
            print("❌ Не найдены файлы с результатами тестирования")
            print("Запустите сначала:")
            print("  python3 quality_test.py")
            print("  python3 compare_test.py")
            return
        
        # Генерируем отчет
        report = generate_summary_report(results)
        
        # Выводим на экран
        print(report)
        
        # Сохраняем в файл
        with open("quality_report.txt", "w", encoding="utf-8") as f:
            f.write(report)
        
        print(f"\n💾 Отчет сохранен в quality_report.txt")
        
    except Exception as e:
        print(f"❌ Ошибка при генерации отчета: {str(e)}")

if __name__ == "__main__":
    main() 