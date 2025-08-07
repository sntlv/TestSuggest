from flask import Flask, request, jsonify
import logging
from suggestions_service import SuggestionsService
from config import Config

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Создание Flask приложения
app = Flask(__name__)

# Инициализация сервиса подсказок
try:
    suggestions_service = SuggestionsService()
    logger.info("Сервис подсказок успешно инициализирован")
except Exception as e:
    logger.error(f"Ошибка инициализации сервиса: {str(e)}")
    suggestions_service = None

@app.route('/', methods=['GET'])
def health_check():
    """Проверка работоспособности сервиса"""
    return jsonify({
        "status": "ok",
        "service": "Search Suggestions API",
        "version": "1.0.0",
        "openai_configured": suggestions_service is not None
    })

@app.route('/suggestions', methods=['GET'])
def get_suggestions():
    """
    Получение поисковых подсказок
    
    Query parameters:
        q (str): Поисковый запрос (обязательный)
        context (str): Дополнительный контекст (опционально)
        metadata (bool): Включить метаданные в ответ (опционально)
    """
    try:
        # Проверка инициализации сервиса
        if not suggestions_service:
            return jsonify({
                "error": "Сервис не инициализирован. Проверьте конфигурацию OpenAI API."
            }), 500
        
        # Получение параметров запроса
        query = request.args.get('q', '').strip()
        context = request.args.get('context', '').strip()
        include_metadata = request.args.get('metadata', 'false').lower() == 'true'
        
        # Валидация запроса
        if not query:
            return jsonify({
                "error": "Параметр 'q' (запрос) является обязательным"
            }), 400
        
        if len(query) < Config.MIN_QUERY_LENGTH:
            return jsonify({
                "error": f"Запрос должен содержать минимум {Config.MIN_QUERY_LENGTH} символа"
            }), 400
        
        # Генерация подсказок
        if include_metadata:
            result = suggestions_service.get_suggestions_with_metadata(query, context)
        else:
            suggestions = suggestions_service.generate_suggestions(query, context)
            result = {
                "query": query,
                "suggestions": suggestions
            }
        
        logger.info(f"Сгенерировано {len(result.get('suggestions', []))} подсказок для запроса: '{query}'")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Ошибка при обработке запроса: {str(e)}")
        return jsonify({
            "error": "Внутренняя ошибка сервера"
        }), 500

@app.route('/suggestions', methods=['POST'])
def post_suggestions():
    """
    Получение поисковых подсказок через POST запрос
    
    JSON body:
        query (str): Поисковый запрос (обязательный)
        context (str): Дополнительный контекст (опционально)
        metadata (bool): Включить метаданные в ответ (опционально)
    """
    try:
        # Проверка инициализации сервиса
        if not suggestions_service:
            return jsonify({
                "error": "Сервис не инициализирован. Проверьте конфигурацию OpenAI API."
            }), 500
        
        # Получение данных из JSON
        data = request.get_json()
        
        if not data:
            return jsonify({
                "error": "Отсутствует JSON данные в запросе"
            }), 400
        
        query = data.get('query', '').strip()
        context = data.get('context', '').strip()
        include_metadata = data.get('metadata', False)
        
        # Валидация запроса
        if not query:
            return jsonify({
                "error": "Поле 'query' является обязательным"
            }), 400
        
        if len(query) < Config.MIN_QUERY_LENGTH:
            return jsonify({
                "error": f"Запрос должен содержать минимум {Config.MIN_QUERY_LENGTH} символа"
            }), 400
        
        # Генерация подсказок
        if include_metadata:
            result = suggestions_service.get_suggestions_with_metadata(query, context)
        else:
            suggestions = suggestions_service.generate_suggestions(query, context)
            result = {
                "query": query,
                "suggestions": suggestions
            }
        
        logger.info(f"Сгенерировано {len(result.get('suggestions', []))} подсказок для запроса: '{query}'")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Ошибка при обработке POST запроса: {str(e)}")
        return jsonify({
            "error": "Внутренняя ошибка сервера"
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Обработчик ошибки 404"""
    return jsonify({
        "error": "Endpoint не найден",
        "available_endpoints": [
            "GET /",
            "GET /suggestions?q=<query>&context=<context>&metadata=<bool>",
            "POST /suggestions"
        ]
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Обработчик внутренних ошибок сервера"""
    logger.error(f"Внутренняя ошибка сервера: {str(error)}")
    return jsonify({
        "error": "Внутренняя ошибка сервера"
    }), 500

if __name__ == '__main__':
    try:
        # Валидация конфигурации
        Config.validate()
        
        logger.info(f"Запуск сервера на {Config.FLASK_HOST}:{Config.FLASK_PORT}")
        logger.info(f"Debug режим: {Config.FLASK_DEBUG}")
        
        app.run(
            host=Config.FLASK_HOST,
            port=Config.FLASK_PORT,
            debug=Config.FLASK_DEBUG
        )
        
    except Exception as e:
        logger.error(f"Ошибка запуска приложения: {str(e)}")
        print(f"\nОшибка: {str(e)}")
        print("Убедитесь, что переменная OPENAI_API_KEY установлена в файле .env") 