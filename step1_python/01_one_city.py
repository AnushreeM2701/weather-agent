"""
Step 1a: call a weather API from Python, for one city.

Run:  python step1_python/01_one_city.py
"""
import requests

URL = "https://api.open-meteo.com/v1/forecast"

# Query parameters. requests turns this dict into
# ?latitude=52.66&longitude=-8.63&current=temperature_2m
params = {"latitude": 52.66, "longitude": -8.63, "current": "temperature_2m"}

r = requests.get(URL, params=params, timeout=10)

print("Full URL sent:", r.url)   # handy: paste it into your browser
print("Status code:", r.status_code)  # 200 = OK

data = r.json()  # JSON text -> Python dict
print("Whole response:", data)

# Walk the nested JSON: data -> "current" -> "temperature_2m"
temp = data["current"]["temperature_2m"]
unit = data["current_units"]["temperature_2m"]
print(f"Limerick is {temp}{unit} right now")
