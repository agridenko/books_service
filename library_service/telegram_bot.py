import requests
from django.conf import settings


def send_telegram_message(text: str) -> dict | None:

    token = settings.TELEGRAM_BOT_TOKEN
    chat_id = settings.TELEGRAM_CHAT_ID

    if not token or not chat_id:
        print("Telegram credentials are not set in .env")
        return None

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }

    try:
        response = requests.post(url, data=payload, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        print(f"Telegram API error: {e}")
        print(f"Response body: {response.text}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Network error sending Telegram message: {e}")
        return None
