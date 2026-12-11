"""
Step 1b: loop over 3 cities, handle errors, print the hottest.

Try this yourself FIRST, then compare with this file.

Run:  python step1_python/02_hottest_city.py
"""
import requests

URL = "https://api.open-meteo.com/v1/forecast"

CITIES = {
    "Limerick": (52.66, -8.63),
    "Dublin": (53.35, -6.26),
    "Mysuru": (12.30, 76.64),
}


def get_temperature(lat: float, lon: float) -> float | None:
    """Return the current temperature in °C, or None if anything goes wrong."""
    params = {"latitude": lat, "longitude": lon, "current": "temperature_2m"}
    try:
        r = requests.get(URL, params=params, timeout=10)
    except requests.RequestException as e:  # no internet, DNS failure, timeout...
        print(f"  Network error: {e}")
        return None

    if r.status_code != 200:
        # 400 = bad parameters, 429 = too many requests, 5xx = their server
        print(f"  API error {r.status_code}: {r.text[:200]}")
        return None

    return r.json()["current"]["temperature_2m"]


def main() -> None:
    results = {}
    for city, (lat, lon) in CITIES.items():
        temp = get_temperature(lat, lon)
        if temp is not None:
            results[city] = temp
            print(f"{city}: {temp}°C")

    if not results:
        print("No temperatures fetched.")
        return

    hottest = max(results, key=results.get)
    print(f"\nHottest: {hottest} at {results[hottest]}°C")


if __name__ == "__main__":
    main()
