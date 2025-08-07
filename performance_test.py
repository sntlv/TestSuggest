#!/usr/bin/env python3
"""
Тестирование производительности сервиса поисковых подсказок
"""

import time
import statistics
from suggestions_service import SuggestionsService

def performance_test():
    """Тестирование производительности"""
    
    print('⚡ ТЕСТИРОВАНИЕ ПРОИЗВОДИТЕЛЬНОСТИ')
    print('=' * 60)
    
    try:
        service = SuggestionsService()
        print('✅ Сервис инициализирован\n')
        
        # Тестовые запросы разной сложности
        test_queries = [
            "как",
            "как приго",
            "python прогр",
            "рест",
            "машинное обучение",
            "лучшие рестораны",
            "погода в",
            "фильмы",
            "программирование на python",
            "рецепт пиццы"
        ]
        
        all_times = []
        results = []
        
        for i, query in enumerate(test_queries, 1):
            print(f"{i:2d}. Тестируем: '{query}'")
            
            # Измеряем время выполнения
            start_time = time.time()
            suggestions = service.generate_suggestions(query)
            end_time = time.time()
            
            response_time = round((end_time - start_time) * 1000, 2)
            all_times.append(response_time)
            
            # Определяем скорость
            if response_time < 1000:
                speed_icon = "🟢"
                speed_text = "Быстро"
            elif response_time < 3000:
                speed_icon = "🟡"
                speed_text = "Средне"
            else:
                speed_icon = "🔴"
                speed_text = "Медленно"
            
            print(f"    {speed_icon} {response_time:6.1f} мс ({speed_text}) - {len(suggestions)} подсказок")
            
            results.append({
                'query': query,
                'time': response_time,
                'suggestions_count': len(suggestions),
                'suggestions': suggestions
            })
            
            # Небольшая пауза между запросами
            time.sleep(0.5)
        
        # Статистика
        print(f"\n{'='*60}")
        print("📊 СТАТИСТИКА ПРОИЗВОДИТЕЛЬНОСТИ")
        print(f"{'='*60}")
        
        avg_time = statistics.mean(all_times)
        min_time = min(all_times)
        max_time = max(all_times)
        median_time = statistics.median(all_times)
        
        print(f"📈 Среднее время:    {avg_time:6.1f} мс")
        print(f"⚡ Минимальное:      {min_time:6.1f} мс")
        print(f"🐌 Максимальное:     {max_time:6.1f} мс")
        print(f"📊 Медиана:          {median_time:6.1f} мс")
        
        # Распределение по скорости
        fast_count = sum(1 for t in all_times if t < 1000)
        medium_count = sum(1 for t in all_times if 1000 <= t < 3000)
        slow_count = sum(1 for t in all_times if t >= 3000)
        
        print(f"\n🎯 РАСПРЕДЕЛЕНИЕ ПО СКОРОСТИ:")
        print(f"🟢 Быстрые (<1с):    {fast_count:2d} ({fast_count/len(all_times)*100:.1f}%)")
        print(f"🟡 Средние (1-3с):   {medium_count:2d} ({medium_count/len(all_times)*100:.1f}%)")
        print(f"🔴 Медленные (>3с):  {slow_count:2d} ({slow_count/len(all_times)*100:.1f}%)")
        
        # Топ самых быстрых и медленных запросов
        sorted_results = sorted(results, key=lambda x: x['time'])
        
        print(f"\n🏆 ТОП-3 САМЫХ БЫСТРЫХ:")
        for i, result in enumerate(sorted_results[:3], 1):
            print(f"  {i}. '{result['query']}' - {result['time']:.1f} мс")
        
        print(f"\n🐌 ТОП-3 САМЫХ МЕДЛЕННЫХ:")
        for i, result in enumerate(sorted_results[-3:], 1):
            print(f"  {i}. '{result['query']}' - {result['time']:.1f} мс")
        
        # Рекомендации по оптимизации
        print(f"\n💡 РЕКОМЕНДАЦИИ:")
        if avg_time > 2000:
            print("  • Рассмотрите кэширование популярных запросов")
            print("  • Проверьте настройки OpenAI API (temperature, max_tokens)")
        if max_time > 5000:
            print("  • Добавьте таймаут для слишком долгих запросов")
        if fast_count / len(all_times) > 0.7:
            print("  • Производительность хорошая! 🎉")
        
    except Exception as e:
        print(f"❌ Ошибка тестирования: {str(e)}")

def quick_benchmark():
    """Быстрый бенчмарк одного запроса"""
    
    print('\n⚡ БЫСТРЫЙ БЕНЧМАРК')
    print('=' * 30)
    
    service = SuggestionsService()
    query = "python програ"
    
    print(f"Запрос: '{query}'")
    print("Выполняем 5 измерений...")
    
    times = []
    for i in range(5):
        start = time.time()
        suggestions = service.generate_suggestions(query)
        end = time.time()
        
        response_time = round((end - start) * 1000, 2)
        times.append(response_time)
        print(f"  {i+1}. {response_time:6.1f} мс")
    
    avg = statistics.mean(times)
    print(f"\n📊 Среднее: {avg:.1f} мс")

if __name__ == "__main__":
    performance_test()
    quick_benchmark() 