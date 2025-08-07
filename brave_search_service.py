#!/usr/bin/env python3
"""
Простой модуль для работы с Brave Search API
"""

import requests
import time
import logging
from typing import List, Dict, Optional
from config import Config

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BraveSearchService:
    """Сервис для работы с Brave Search API"""
    
    def __init__(self):
        """Инициализация сервиса"""
        self.api_key = Config.BRAVE_API_KEY or "BSAqgxDurwMEiq7zGIIjwdnDHJ4FIQY"  # Fallback ключ для тестирования
        self.base_url = "https://api.search.brave.com/res/v1/web/search"
        self.headers = {
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "X-Subscription-Token": self.api_key
        }
        
        if not Config.BRAVE_API_KEY:
            logger.warning("BRAVE_API_KEY не установлен, используется тестовый ключ")
    
    def search(self, query: str, count: int = 5, country: str = "US") -> Dict:
        """
        Выполняет поиск через Brave Search API
        
        Args:
            query: Поисковый запрос
            count: Количество результатов (максимум 20)
            country: Код страны для локализации результатов
            
        Returns:
            Словарь с результатами поиска и метаданными
        """
        start_time = time.time()
        
        try:
            # Параметры запроса
            params = {
                "q": query,
                "count": min(count, 20),  # Brave API ограничивает до 20 результатов
                "search_lang": "en",
                "country": country,
                "safesearch": "moderate",
                "freshness": "all"
            }
            
            logger.info(f"Выполняю поиск в Brave: '{query}'")
            
            # Выполняем запрос
            response = requests.get(
                self.base_url,
                headers=self.headers,
                params=params,
                timeout=10
            )
            
            response_time = round((time.time() - start_time) * 1000, 2)
            
            if response.status_code == 200:
                data = response.json()
                
                # Извлекаем основные результаты
                web_results = data.get("web", {}).get("results", [])
                
                # Форматируем результаты
                formatted_results = []
                for result in web_results:
                    formatted_results.append({
                        "title": result.get("title", ""),
                        "url": result.get("url", ""),
                        "description": result.get("description", ""),
                        "published": result.get("age", "")
                    })
                
                return {
                    "success": True,
                    "query": query,
                    "results": formatted_results,
                    "total_results": len(formatted_results),
                    "response_time_ms": response_time,
                    "source": "brave_search",
                    "raw_data": data  # Для отладки
                }
            
            else:
                logger.error(f"Ошибка Brave API: {response.status_code} - {response.text}")
                return {
                    "success": False,
                    "error": f"HTTP {response.status_code}: {response.text}",
                    "query": query,
                    "results": [],
                    "response_time_ms": response_time
                }
                
        except requests.exceptions.Timeout:
            response_time = round((time.time() - start_time) * 1000, 2)
            logger.error(f"Таймаут при запросе к Brave API")
            return {
                "success": False,
                "error": "Таймаут запроса",
                "query": query,
                "results": [],
                "response_time_ms": response_time
            }
            
        except requests.exceptions.RequestException as e:
            response_time = round((time.time() - start_time) * 1000, 2)
            logger.error(f"Ошибка сети при запросе к Brave API: {str(e)}")
            return {
                "success": False,
                "error": f"Ошибка сети: {str(e)}",
                "query": query,
                "results": [],
                "response_time_ms": response_time
            }
            
        except Exception as e:
            response_time = round((time.time() - start_time) * 1000, 2)
            logger.error(f"Неожиданная ошибка при работе с Brave API: {str(e)}")
            return {
                "success": False,
                "error": f"Неожиданная ошибка: {str(e)}",
                "query": query,
                "results": [],
                "response_time_ms": response_time
            }
    
    def get_search_suggestions(self, query: str) -> List[str]:
        """
        Получает поисковые подсказки (если доступно в API)
        Пока что возвращает пустой список, так как Brave API не предоставляет suggestions endpoint
        
        Args:
            query: Частичный поисковый запрос
            
        Returns:
            Список подсказок (пока пустой)
        """
        # Brave Search API не предоставляет отдельный endpoint для подсказок
        # Можно было бы извлекать популярные запросы из результатов поиска,
        # но это не очень эффективно для автодополнения
        logger.info(f"Brave API не поддерживает подсказки для: '{query}'")
        return []
    
    def search_with_metadata(self, query: str, count: int = 5) -> Dict:
        """
        Выполняет поиск с дополнительными метаданными
        
        Args:
            query: Поисковый запрос
            count: Количество результатов
            
        Returns:
            Расширенный словарь с метаданными
        """
        result = self.search(query, count)
        
        # Добавляем дополнительные метаданные
        if result["success"]:
            result.update({
                "api_provider": "Brave Search",
                "api_version": "v1",
                "search_type": "web",
                "has_suggestions": False,  # Brave API не поддерживает подсказки
                "max_results": 20
            })
        
        return result 