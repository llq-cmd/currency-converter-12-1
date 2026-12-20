import requests

API_URL = "https://www.cbr-xml-daily.ru/daily_json.js"


def fetch_rates() -> dict:
    """Получение курсов валют через API ЦБ РФ."""
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        valute = data.get("Valute", {})
        rates = {"RUB": 1.0}
        for code, info in valute.items():
            value = info.get("Value")
            if value is not None:
                rates[code] = float(value)
        return rates
    except Exception as e:
        print(f"Ошибка получения курсов валют: {e}")
        return {}
