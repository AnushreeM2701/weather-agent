import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

while True:
    city = input("\nEnter a city (or 'q' to quit): ").strip()
    if city.lower() == "q":
        break

    # Call 1: city name -> coordinates
    r = requests.get(GEOCODE_URL, params={"name": city, "count": 1}, timeout=10)
    if r.status_code != 200:
        print(f"Geocoding error {r.status_code}")
        continue

    results = r.json().get("results")   # missing if the city wasn't found
    if not results:
        print(f"Sorry, I couldn't find '{city}'.")
        continue

    place = results[0]
    lat, lon = place["latitude"], place["longitude"]

    # Call 2: coordinates -> temperature
    r = requests.get(
        FORECAST_URL,
        params={"latitude": lat, "longitude": lon, "current": "temperature_2m"},
        timeout=10,
    )
    if r.status_code != 200:
        print(f"Weather error {r.status_code}")
        continue

    temp = r.json()["current"]["temperature_2m"]
    print(f"{place['name']}, {place.get('country', '')}: {temp}°C")