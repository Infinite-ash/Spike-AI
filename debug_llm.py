import requests
from app.utils.config import settings

def list_models():
    url = f"{settings.LITE_LLM_BASE_URL}/models"
    headers = {
        "Authorization": f"Bearer {settings.LITE_LLM_KEY}"
    }
    
    print(f"Requesting: {url}")
    try:
        response = requests.get(url, headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Body: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_models()
