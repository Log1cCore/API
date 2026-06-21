import requests
from flask import Flask, request, Response
import json

app = Flask(__name__)

API_KEY = "25ce793a3b4561adb36c1c00d85ce64f"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

def json_response(data, status=200):
    return Response(
        json.dumps(data, ensure_ascii=False),
        mimetype='application/json; charset=utf-8',
        status=status
    )

@app.route('/weather')
def get_weather():
    city = request.args.get('city')
    if not city:
        return json_response({"error": "Параметр 'city' обязателен"}, 400)

    try:
        response = requests.get(
            BASE_URL,
            params={'q': city, 'appid': API_KEY, 'units': 'metric', 'lang': 'ru'},
            timeout=5
        )

        if response.status_code == 401:
            return json_response({"error": "Неверный API-ключ"}, 401)
        elif response.status_code == 404:
            return json_response({"error": "Город не найден"}, 404)
        elif response.status_code != 200:
            return json_response({"error": f"Неизвестная ошибка API: {response.status_code}"}, 500)

        data = response.json()
        result = {
            "город": data["name"],
            "температура": round(data["main"]["temp"]),
            "описание": data["weather"][0]["description"],
            "влажность": data["main"]["humidity"],
            "ветер": data["wind"]["speed"] if "wind" in data else 0
        }
        return json_response(result)

    except requests.exceptions.Timeout:
        return json_response({"error": "Превышено время ожидания"}, 504)
    except requests.exceptions.RequestException:
        return json_response({"error": "Ошибка при выполнении запроса"}, 500)

if __name__ == '__main__':
    app.run(debug=True)