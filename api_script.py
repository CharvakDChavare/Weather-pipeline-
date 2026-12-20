import csv
import requests
from datetime import datetime
from pathlib import Path

CITIES = {
    "Delhi": (28.6519, 77.2315),
    "Kolkata": (22.5626,88.363),
    "Bengaluru": (12.9719,77.5937),
    "Mumbai":(19.0728,72.8826),
    "Nagpure":(21.1463,79.0849)
}

FILE = Path("daily_weather.csv")
URL = "https://api.open-meteo.com/v1/forecast"

FIELDS = [
    "date",
    "city",
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "wind_speed_10m_max",
    "weather_code",
]

def fetch_daily_weather():

    latitudes = ",".join(str(lat) for _, (lat, _) in CITIES.items())
    longitudes = ",".join(str(lon) for _, (_, lon) in CITIES.items())

    params = {
        "latitude": latitudes,
        "longitude": longitudes,
        "daily": ",".join([
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "wind_speed_10m_max",
            "weather_code",
        ]),
        "timezone": "Asia/Kolkata",
        "forecast_days": 1
    }

    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    if isinstance(data, dict):
        data = [data]

    rows=[]

    for city, weather in zip(CITIES, data):
        daily = weather["daily"]
        rows.append({
            "date": daily["time"][0],
            "city": city,
            "temperature_2m_max": daily["temperature_2m_max"][0],
            "temperature_2m_min": daily["temperature_2m_min"][0],
            "precipitation_sum" : daily["precipitation_sum"][0],
            "wind_speed_10m_max": daily["wind_speed_10m_max"][0],
            "weather_code": daily["weather_code"][0]
        })

    return rows

def save_rows(rows):

        file_exists = FILE.exists()

        with FILE.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            if not file_exists:
                writer.writeheader()
            writer.writerows(rows)

def main():
    rows = fetch_daily_weather()

    for row in rows:
        print(
            f"{row['city']}: {row['temperature_2m_min']}–"
            f"{row['temperature_2m_max']}°C, "
            f"rain {row['precipitation_sum']} mm, "
            f"wind {row['wind_speed_10m_max']} km/h"
        )

    save_rows(rows)
    print(f"\nSaved {len(rows)} rows to {FILE.resolve()}")

if __name__ == "__main__":
    main()