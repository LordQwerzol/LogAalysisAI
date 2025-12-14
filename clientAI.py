import requests
import json
import time

class OptimizedLogAnalyzer:
    def __init__(self):
        self.base_url = "http://127.0.0.1:5000"

    def check_connection(self, timeout: int = 10) -> bool:
        """
        Проверяет подключение к модели. True если подключение успешно, False в противном случае
        """
        test_prompt = {
            "prompt": "test",
            "max_tokens": 10
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/v1/completions",
                json=test_prompt,
                timeout=timeout
            )
            
            if response.status_code == 200:
                self.connected = True
                self.last_check = time.time()
                print("✓ Подключение к AI серверу успешно")
                return True
            return False
        
        except requests.exceptions.ConnectionError:
            return False
        except requests.exceptions.Timeout:
            return False
        except Exception as e:
            return False
        
            
        
    def analyze_logs_optimized(self, log_text):
        """Оптимизированный метод анализа"""
        
        # Упрощенный но эффективный промпт
        prompt = f"""
Ты - эксперт по анализу логов Linux. Анализируй лог ниже и выдавай JSON.
ИНСТРУКЦИИ:
1. Ищи только ошибки, предупреждения и угрозы безопасности
2. Формат: JSON с массивом 'critical_events'
3. Каждый элемент: line_number, category, severity, recommendation
4. Категории: ERROR, WARNING, INFO, SECURITY_THREAT
5. Серьезность: LOW, MEDIUM, HIGH, CRITICAL

ЛОГ ДЛЯ АНАЛИЗА:
{log_text}

ОТВЕТ (начинай сразу с {{) Без дополнительных комментариев! ТОЛЬКО JSON!

Пример правильного ответа:
{{"critical_events": [{{"line_number": 1, "category": "SECURITY_THREAT", "severity": "HIGH", "recommendation": "Настроить fail2ban"}}]}}


"""
        params = {
            "prompt": prompt,
            "max_tokens": 1500,
            "temperature": 0.1,  
            "top_p": 0.95,
            "top_k": 40,
            "repetition_penalty": 1.05,
            "stop": ["\n\n", "###"],
            "seed": 42
        }
        try:
            response = requests.post(
                f"{self.base_url}/v1/completions",
                json=params,
                timeout=180
            )
            
            if response.status_code == 200:
                result = response.json()
                text = result["choices"][0]["text"].strip()
                print(f"Ответ от нейросети: {text[:300]}...")  # Ограничиваем вывод для отладки
                
                # ИСПРАВЛЕНИЕ 1: Удаляем лишние закрывающие скобки в конце
                while text.endswith('}') and text.count('{') < text.count('}'):
                    text = text[:-1].rstrip()
                    print("Удалена лишняя закрывающая скобка")
                
                # ИСПРАВЛЕНИЕ 2: Ищем сбалансированный JSON
                def find_balanced_json(text):
                    """Находит сбалансированный JSON в тексте"""
                    start = text.find('{')
                    if start == -1:
                        return None
                    
                    brace_count = 0
                    in_string = False
                    escape_next = False
                    
                    for i in range(start, len(text)):
                        char = text[i]
                        
                        if escape_next:
                            escape_next = False
                            continue
                        
                        if char == '\\':
                            escape_next = True
                            continue
                        
                        if char == '"' and not escape_next:
                            in_string = not in_string
                            continue
                        
                        if not in_string:
                            if char == '{':
                                brace_count += 1
                            elif char == '}':
                                brace_count -= 1
                                if brace_count == 0:
                                    # Нашли сбалансированный JSON
                                    return text[start:i+1]
                    
                    return None
                
                # Пробуем найти сбалансированный JSON
                json_str = find_balanced_json(text)
                
                if json_str:
                    try:
                        # ИСПРАВЛЕНИЕ 3: Пытаемся распарсить
                        data = json.loads(json_str)
                        
                        # ИСПРАВЛЕНИЕ 4: Исправляем дублирование line_number, если есть
                        if "critical_events" in data and isinstance(data["critical_events"], list):
                            for event in data["critical_events"]:
                                if isinstance(event, dict):
                                    # Проверяем наличие дублирования line_number
                                    if "line_number" in event and isinstance(event["line_number"], list):
                                        # Берем первое значение из списка
                                        event["line_number"] = event["line_number"][0]
                                    elif "line_number" in event and isinstance(event["line_number"], str):
                                        # Пробуем преобразовать строку в число
                                        try:
                                            event["line_number"] = int(event["line_number"])
                                        except:
                                            event["line_number"] = 1
                        
                        return data
                        
                    except json.JSONDecodeError as e:
                        print(f"Ошибка парсинга JSON: {e}")
                        # Выводим проблемный JSON для отладки
                        print(f"Проблемный JSON: {json_str[:500]}")
                        return None
                
                # Fallback: старая логика
                if text.startswith("{") and text.endswith("}"):
                    try:
                        return json.loads(text)
                    except json.JSONDecodeError as e:
                        print(f"Ошибка парсинга: {e}")
                        return None
            
            return None
            
        except Exception as e:
            print(f"Ошибка: {e}")
            return None

def get_rezults(path_log_file:str):
    analyzer = OptimizedLogAnalyzer()
    with open(path_log_file, "r") as f:
        logs = f.read()[:2000]  

    result = analyzer.analyze_logs_optimized(logs)
    return result
    
def test():
    result = get_rezults("test-logs/test_log.log")
    print(json.dumps(result, indent=2, ensure_ascii=False))

def test_connect():
    analyzer = OptimizedLogAnalyzer()
    flag = analyzer.check_connection()
    print(flag)
    return flag

if __name__ == "__main__":
    if test_connect():
        test()