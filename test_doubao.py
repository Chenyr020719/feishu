import requests
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("DOUBAO_API_KEY")
endpoint = os.getenv("DOUBAO_ENDPOINT")

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "ep-20260423222610-xbx2l",
    "messages": [
        {"role": "user", "content": "你好，请介绍一下你自己"}
    ],
    "temperature": 0.7,
    "max_tokens": 100
}

response = requests.post(endpoint, headers=headers, json=payload)
print(response.json())