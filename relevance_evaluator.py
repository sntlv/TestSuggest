#!/usr/bin/env python3
"""
Класс для оценки релевантности поисковых подсказок через OpenAI API
"""

import openai
import json
import logging
from typing import List, Dict, Tuple
from config import Config

logger = logging.getLogger(__name__)

class RelevanceEvaluator:
    """Оценивает релевантность поисковых подсказок с помощью OpenAI API"""
    
    def __init__(self):
        """Инициализация оценщика"""
        Config.validate()
        self.client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
        self.evaluation_model = Config.OPENAI_EVALUATION_MODEL
        
    def evaluate_suggestions_relevance(self, query: str, suggestions: List[str]) -> Dict:
        """
        Оценивает релевантность списка подсказок для запроса
        
        Args:
            query: Исходный поисковый запрос
            suggestions: Список подсказок для оценки
            
        Returns:
            Словарь с результатами оценки
        """
        if not suggestions:
            return {
                "query": query,
                "evaluations": [],
                "summary": {
                    "fully_relevant": 0,
                    "partially_relevant": 0,
                    "not_relevant": 0,
                    "total": 0,
                    "relevance_score": 0.0
                }
            }
        
        try:
            # Создаем промпт для оценки
            prompt = self._create_evaluation_prompt(query, suggestions)
            
            # Запрос к OpenAI для оценки
            response = self.client.chat.completions.create(
                model=self.evaluation_model,
                messages=[
                    {
                        "role": "system",
                        "content": "Ты - эксперт по оценке качества поисковых подсказок. Твоя задача - объективно оценить релевантность каждой подсказки к исходному запросу."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                #max_tokens=1000,
                #temperature=0.1  # Низкая температура для более консистентных оценок
            )
            
            # Парсим ответ
            evaluation_result = self._parse_evaluation_response(
                response.choices[0].message.content, 
                query, 
                suggestions
            )
            
            return evaluation_result
            
        except Exception as e:
            logger.error(f"Ошибка при оценке релевантности: {str(e)}")
            # Возвращаем базовую оценку в случае ошибки
            return self._fallback_evaluation(query, suggestions)
    
    def _create_evaluation_prompt(self, query: str, suggestions: List[str]) -> str:
        """Создает промпт для оценки релевантности"""
        
        suggestions_text = "\n".join([f"{i+1}. {suggestion}" for i, suggestion in enumerate(suggestions)])
        
        prompt = f"""
Оцени релевантность каждой поисковой подсказки к исходному запросу.

ИСХОДНЫЙ ЗАПРОС: "{query}"

ПОДСКАЗКИ ДЛЯ ОЦЕНКИ:
{suggestions_text}

КРИТЕРИИ ОЦЕНКИ:
- ПОЛНОСТЬЮ РЕЛЕВАНТНА (3 балла): Подсказка напрямую связана с запросом, отвечает на намерение пользователя, исправляет опечатки или улучшает формулировку
- ЧАСТИЧНО РЕЛЕВАНТНА (2 балла): Подсказка связана с запросом, но может быть не совсем точной или касаться смежной темы
- НЕ РЕЛЕВАНТНА (1 балл): Подсказка не связана с запросом или совершенно не соответствует намерению пользователя

ОСОБЫЕ СЛУЧАИ:
- Если запрос содержит опечатки, подсказки с исправленной версией считаются ПОЛНОСТЬЮ РЕЛЕВАНТНЫМИ
- Если запрос неполный (например "как готов"), подсказки с логическим дополнением ("как готовить...") считаются ПОЛНОСТЬЮ РЕЛЕВАНТНЫМИ
- Подсказки, которые улучшают или уточняют запрос, считаются ПОЛНОСТЬЮ РЕЛЕВАНТНЫМИ

ФОРМАТ ОТВЕТА (строго соблюдай):
1: [ПОЛНОСТЬЮ/ЧАСТИЧНО/НЕ] - краткое обоснование
2: [ПОЛНОСТЬЮ/ЧАСТИЧНО/НЕ] - краткое обоснование
...

Пример:
1: ПОЛНОСТЬЮ - исправляет опечатку и дает точный ответ
2: ЧАСТИЧНО - связано с темой, но не совсем точно
3: НЕ - совершенно другая тема

Оцени каждую подсказку:
"""
        
        return prompt
    
    def _parse_evaluation_response(self, response_text: str, query: str, suggestions: List[str]) -> Dict:
        """Парсит ответ OpenAI с оценками релевантности"""
        
        evaluations = []
        fully_relevant = 0
        partially_relevant = 0
        not_relevant = 0
        
        lines = response_text.strip().split('\n')
        
        for i, suggestion in enumerate(suggestions):
            # Ищем оценку для текущей подсказки
            evaluation_line = None
            for line in lines:
                if line.strip().startswith(f"{i+1}:"):
                    evaluation_line = line.strip()
                    break
            
            if evaluation_line:
                # Парсим оценку
                if "ПОЛНОСТЬЮ" in evaluation_line.upper():
                    relevance = "fully_relevant"
                    score = 3
                    fully_relevant += 1
                elif "ЧАСТИЧНО" in evaluation_line.upper():
                    relevance = "partially_relevant"
                    score = 2
                    partially_relevant += 1
                else:  # НЕ релевантна
                    relevance = "not_relevant"
                    score = 1
                    not_relevant += 1
                
                # Извлекаем обоснование
                reason = evaluation_line.split(" - ", 1)[1] if " - " in evaluation_line else "Нет обоснования"
                
            else:
                # Если не удалось распарсить, ставим среднюю оценку
                relevance = "partially_relevant"
                score = 2
                reason = "Не удалось получить оценку"
                partially_relevant += 1
            
            evaluations.append({
                "suggestion": suggestion,
                "relevance": relevance,
                "score": score,
                "reason": reason
            })
        
        # Вычисляем общий балл релевантности
        total_score = sum(eval_item["score"] for eval_item in evaluations)
        max_possible_score = len(suggestions) * 3
        relevance_score = (total_score / max_possible_score * 100) if max_possible_score > 0 else 0
        
        return {
            "query": query,
            "evaluations": evaluations,
            "summary": {
                "fully_relevant": fully_relevant,
                "partially_relevant": partially_relevant,
                "not_relevant": not_relevant,
                "total": len(suggestions),
                "relevance_score": round(relevance_score, 1)
            },
            "raw_response": response_text
        }
    
    def _fallback_evaluation(self, query: str, suggestions: List[str]) -> Dict:
        """Базовая оценка в случае ошибки API"""
        
        evaluations = []
        query_lower = query.lower().strip()
        
        for suggestion in suggestions:
            suggestion_lower = suggestion.lower().strip()
            
            # Простая эвристическая оценка
            if suggestion_lower.startswith(query_lower):
                relevance = "fully_relevant"
                score = 3
                reason = "Начинается с запроса (базовая оценка)"
            elif any(word in suggestion_lower for word in query_lower.split() if len(word) > 2):
                relevance = "partially_relevant" 
                score = 2
                reason = "Содержит ключевые слова (базовая оценка)"
            else:
                relevance = "not_relevant"
                score = 1
                reason = "Нет явной связи (базовая оценка)"
            
            evaluations.append({
                "suggestion": suggestion,
                "relevance": relevance,
                "score": score,
                "reason": reason
            })
        
        # Подсчет статистики
        fully_relevant = sum(1 for e in evaluations if e["relevance"] == "fully_relevant")
        partially_relevant = sum(1 for e in evaluations if e["relevance"] == "partially_relevant")
        not_relevant = sum(1 for e in evaluations if e["relevance"] == "not_relevant")
        
        total_score = sum(e["score"] for e in evaluations)
        max_possible_score = len(suggestions) * 3
        relevance_score = (total_score / max_possible_score * 100) if max_possible_score > 0 else 0
        
        return {
            "query": query,
            "evaluations": evaluations,
            "summary": {
                "fully_relevant": fully_relevant,
                "partially_relevant": partially_relevant,
                "not_relevant": not_relevant,
                "total": len(suggestions),
                "relevance_score": round(relevance_score, 1)
            },
            "raw_response": "Использована базовая оценка (ошибка API)"
        }

def main():
    """Тестирование оценщика релевантности"""
    evaluator = RelevanceEvaluator()
    
    # Тестовые примеры
    test_cases = [
        {
            "query": "погда москва",
            "suggestions": [
                "погода в Москве сегодня",
                "погода в Санкт-Петербурге", 
                "рецепты борща",
                "как готовить пиццу"
            ]
        },
        {
            "query": "програм",
            "suggestions": [
                "программирование для начинающих",
                "программа тренировок",
                "как готовить суп"
            ]
        }
    ]
    
    for test_case in test_cases:
        print(f"\n🔍 Тест: '{test_case['query']}'")
        print("-" * 50)
        
        result = evaluator.evaluate_suggestions_relevance(
            test_case["query"], 
            test_case["suggestions"]
        )
        
        print(f"📊 Общий балл релевантности: {result['summary']['relevance_score']}%")
        print(f"📈 Статистика:")
        print(f"  • Полностью релевантных: {result['summary']['fully_relevant']}")
        print(f"  • Частично релевантных: {result['summary']['partially_relevant']}")
        print(f"  • Не релевантных: {result['summary']['not_relevant']}")
        
        print(f"\n💡 Детальные оценки:")
        for eval_item in result["evaluations"]:
            relevance_emoji = {"fully_relevant": "✅", "partially_relevant": "⚠️", "not_relevant": "❌"}
            emoji = relevance_emoji.get(eval_item["relevance"], "❓")
            print(f"  {emoji} '{eval_item['suggestion']}' - {eval_item['reason']}")

if __name__ == "__main__":
    main() 