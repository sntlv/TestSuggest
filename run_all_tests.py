#!/usr/bin/env python3
"""
Запуск всех тестов качества одной командой
Быстрое и полное тестирование системы поисковых подсказок
"""

import subprocess
import sys
import time

def run_command(command, description):
    """Запускает команду и выводит результат"""
    print(f"\n🚀 {description}")
    print("=" * 60)
    
    try:
        start_time = time.time()
        result = subprocess.run([sys.executable] + command.split()[1:], 
                              capture_output=False, 
                              text=True, 
                              check=True)
        
        execution_time = time.time() - start_time
        print(f"✅ Завершено за {execution_time:.1f} сек")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка выполнения: {e}")
        return False
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")
        return False

def main():
    """Основная функция для запуска всех тестов"""
    print("🧪 ПОЛНОЕ ТЕСТИРОВАНИЕ КАЧЕСТВА ПОИСКОВЫХ ПОДСКАЗОК")
    print("=" * 80)
    print("Будут выполнены следующие тесты:")
    print("  1. Комплексное тестирование качества (quality_test.py)")
    print("  2. Сравнительное тестирование (compare_test.py)")
    print("  3. Генерация итогового отчета (generate_report.py)")
    print("")
    
    # Запрашиваем подтверждение
    try:
        confirm = input("Продолжить? (y/N): ").strip().lower()
        if confirm not in ['y', 'yes', 'да']:
            print("Тестирование отменено.")
            return
    except KeyboardInterrupt:
        print("\nТестирование отменено.")
        return
    
    total_start_time = time.time()
    results = []
    
    # Список тестов
    tests = [
        ("python3 quality_test.py", "Комплексное тестирование качества"),
        ("python3 compare_test.py", "Сравнительное тестирование"),
        ("python3 generate_report.py", "Генерация итогового отчета")
    ]
    
    # Выполняем тесты
    for command, description in tests:
        success = run_command(command, description)
        results.append((description, success))
    
    total_time = time.time() - total_start_time
    
    # Итоговый отчет
    print("\n" + "=" * 80)
    print("📋 ИТОГИ ТЕСТИРОВАНИЯ")
    print("=" * 80)
    
    successful_tests = sum(1 for _, success in results if success)
    total_tests = len(results)
    
    print(f"Общее время выполнения: {total_time:.1f} сек")
    print(f"Успешно выполнено: {successful_tests}/{total_tests} тестов")
    print("")
    
    print("Результаты по тестам:")
    for description, success in results:
        status = "✅ Успешно" if success else "❌ Ошибка"
        print(f"  • {description}: {status}")
    
    if successful_tests == total_tests:
        print("\n🎉 Все тесты выполнены успешно!")
        print("\n📁 Созданные файлы:")
        print("  • quality_test_results.json - подробные результаты качества")
        print("  • comparative_test_results.json - результаты сравнительных тестов")
        print("  • quality_report.txt - итоговый отчет")
        
        print("\n🔍 Для быстрого тестирования отдельных запросов используйте:")
        print("  python3 quick_test.py \"ваш запрос\"")
        print("  python3 quick_test.py  # интерактивный режим")
        
    else:
        print(f"\n⚠️  Выполнено {successful_tests} из {total_tests} тестов")
        print("Проверьте ошибки выше и повторите тестирование.")

if __name__ == "__main__":
    main() 