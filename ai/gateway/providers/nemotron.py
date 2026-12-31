import json

class NemotronAdapter:
    def __init__(self, api_key="", timeout=30, max_retries=3):
        self.api_key = api_key
        self.timeout = timeout
        self.max_retries = max_retries
    
    def parse_response(self, data):
        try:
            if "choices" in data and len(data["choices"]) > 0:
                choice = data["choices"][0]
                message = choice.get("message", {})
                return {
                    "role": message.get("role", "assistant"),
                    "content": message.get("content", ""),
                }
            return {"role": "assistant", "content": str(data)}
        except Exception:
            return {"role": "assistant", "content": ""}
    
    def handle_status(self, response):
        status_code = response.status_code
        if status_code == 200:
            return self.parse_response(json.loads(response.text))
        elif status_code == 401:
            raise Exception("Authentication failed")
        elif status_code == 429:
            raise Exception("Rate limited")
        elif status_code >= 500:
            raise Exception(f"Server error: {status_code}")
        raise Exception(f"HTTP error: {status_code}")
