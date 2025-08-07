#!/usr/bin/env python3
"""
Простой веб-интерфейс для тестирования сервиса поисковых подсказок
"""

from flask import Flask, render_template, request, jsonify
import logging
from suggestions_service import SuggestionsService
from brave_search_service import BraveSearchService
from config import Config

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Создание Flask приложения
app = Flask(__name__)

# Инициализация сервисов
try:
    suggestions_service = SuggestionsService()
    logger.info("Сервис подсказок успешно инициализирован")
except Exception as e:
    logger.error(f"Ошибка инициализации сервиса подсказок: {str(e)}")
    suggestions_service = None

try:
    brave_service = BraveSearchService()
    logger.info("Сервис Brave Search успешно инициализирован")
except Exception as e:
    logger.error(f"Ошибка инициализации Brave Search: {str(e)}")
    brave_service = None

@app.route('/')
def index():
    """Главная страница с интерфейсом"""
    return render_template('index.html')

@app.route('/api/suggestions')
def get_suggestions_api():
    """API endpoint для получения подсказок"""
    import time
    start_time = time.time()
    
    try:
        # Проверка инициализации сервиса
        if not suggestions_service:
            return jsonify({
                "error": "Сервис не инициализирован",
                "suggestions": [],
                "response_time_ms": round((time.time() - start_time) * 1000, 2)
            }), 500
        
        # Получение параметров
        query = request.args.get('q', '').strip()
        
        # Валидация
        if not query:
            return jsonify({
                "suggestions": [],
                "response_time_ms": round((time.time() - start_time) * 1000, 2)
            })
        
        if len(query) < Config.MIN_QUERY_LENGTH:
            return jsonify({
                "suggestions": [],
                "response_time_ms": round((time.time() - start_time) * 1000, 2)
            })
        
        # Генерация подсказок
        openai_start = time.time()
        suggestions = suggestions_service.generate_suggestions(query)
        openai_time = round((time.time() - openai_start) * 1000, 2)
        
        total_time = round((time.time() - start_time) * 1000, 2)
        
        return jsonify({
            "query": query,
            "suggestions": suggestions,
            "count": len(suggestions),
            "response_time_ms": total_time,
            "openai_time_ms": openai_time,
            "processing_time_ms": round(total_time - openai_time, 2)
        })
        
    except Exception as e:
        logger.error(f"Ошибка API: {str(e)}")
        return jsonify({
            "error": "Внутренняя ошибка сервера",
            "suggestions": [],
            "response_time_ms": round((time.time() - start_time) * 1000, 2)
        }), 500

@app.route('/api/search')
def search_results():
    """API endpoint для получения результатов поиска через Brave"""
    import time
    start_time = time.time()
    
    try:
        # Проверка инициализации сервиса
        if not brave_service:
            return jsonify({
                "error": "Brave Search не инициализирован",
                "results": [],
                "response_time_ms": round((time.time() - start_time) * 1000, 2)
            }), 500
        
        # Получение параметров
        query = request.args.get('q', '').strip()
        count = int(request.args.get('count', 5))
        
        # Валидация
        if not query:
            return jsonify({
                "results": [],
                "response_time_ms": round((time.time() - start_time) * 1000, 2)
            })
        
        # Выполняем поиск
        search_result = brave_service.search(query, count)
        
        total_time = round((time.time() - start_time) * 1000, 2)
        
        return jsonify({
            "query": query,
            "success": search_result.get("success", False),
            "results": search_result.get("results", []),
            "total_results": search_result.get("total_results", 0),
            "source": search_result.get("source", "brave_search"),
            "response_time_ms": total_time,
            "brave_api_time_ms": search_result.get("response_time_ms", 0),
            "error": search_result.get("error")
        })
        
    except Exception as e:
        logger.error(f"Ошибка поиска: {str(e)}")
        return jsonify({
            "error": "Ошибка при выполнении поиска",
            "results": [],
            "response_time_ms": round((time.time() - start_time) * 1000, 2)
        }), 500

if __name__ == '__main__':
    try:
        Config.validate()
        logger.info("Запуск веб-интерфейса...")
        app.run(
            host='127.0.0.1',
            port=8080,
            debug=True
        )
    except Exception as e:
        logger.error(f"Ошибка запуска: {str(e)}")
        print(f"Убедитесь, что OPENAI_API_KEY установлен в .env файле") 