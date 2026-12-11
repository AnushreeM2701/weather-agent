"""
Step 3: a tiny MCP server with one tool, get_temperature(city).

An MCP server exposes "tools" that an AI app (Claude Desktop) can call.
Claude reads the tool's name, docstring and type hints, decides when to
call it, and gets the return value back.

Note on versions: in the MCP Python SDK v1 this class was called FastMCP
(`from mcp.server.fastmcp import FastMCP`). In v2 it is MCPServer.
The usage is the same.

Test it on its own:   python mcp_server/weather_server.py --test Limerick
Run as MCP server:    Claude Desktop starts it for you (see README).
"""
import sys

import requests
from mcp.server.mcpserver import MCPServer

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

mcp = MCPServer("weather")


def _geocode(city: str) -> dict:
    """City name -> {name, country, latitude, longitude}. Raises ValueError if not found."""
    r = requests.get(GEOCODE_URL, params={"name": city, "count": 1}, timeout=10)
    r.raise_for_status()
    results = r.json().get("results")
    if not results:
        raise ValueError(f"Could not find a city called '{city}'.")
    return results[0]


@mcp.tool()
def get_temperature(city: str) -> str:
    """Get the current air temperature (°C) for a city, e.g. 'Limerick' or 'Mysuru'."""
    try:
        place = _geocode(city)
        r = requests.get(
            FORECAST_URL,
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m",
            },
            timeout=10,
        )
        r.raise_for_status()
        temp = r.json()["current"]["temperature_2m"]
    except ValueError as e:
        return str(e)
    except requests.RequestException as e:
        return f"Weather service error: {e}"

    return f"{place['name']}, {place.get('country', '')}: {temp}°C right now"


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--test":
        # Quick check without Claude: python weather_server.py --test Dublin
        print(get_temperature(" ".join(sys.argv[2:])))
    else:
        # Default: talk to Claude Desktop over stdin/stdout.
        # Do NOT print() anything here, it would corrupt the MCP messages.
        mcp.run()
