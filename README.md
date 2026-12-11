# Weather Agent

A small project where I get live temperature data in three ways: with Python, with an n8n automation, and with an AI agent (Claude) using my own MCP server.

All weather data comes from [Open-Meteo](https://open-meteo.com), a free API that needs no key.

---

## 1. Python scripts

- `step1_python/01_one_city.py` gets the temperature for one city.
- `step1_python/02_hottest_city.py` checks 3 cities and prints the hottest one.
- `step1_python/city_temp.py` lets you type any city name and shows its temperature.

```bash
python step1_python/city_temp.py
```

---

## 2. n8n heat alert

When a city is sent to the workflow, it checks the temperature. If it is above 25°C, Google Gemini writes a short heat warning and sends it to my phone on Telegram.

```
Webhook → Get temperature → Above 25°C? → Gemini writes warning → Telegram
```

![n8n workflow](docs/screenshots/n8n-workflow.png)

Test it by sending a city to the webhook:

```bash
curl -X POST http://localhost:5678/webhook-test/heat-alert \
  -H "Content-Type: application/json" \
  -d '{"city": "Chennai", "lat": 13.08, "lon": 80.27}'
```

The workflow file is `n8n/heat-alert-workflow.json`. You can import it into n8n and add your own Gemini and Telegram credentials.

---

## 3. MCP server for Claude

`mcp_server/weather_server.py` gives Claude a tool called `get_temperature(city)`. When I ask Claude "Which is warmer today, Limerick or Mysuru?", it decides by itself to call my tool for both cities and compares them.

![Claude using my MCP server](docs/screenshots/claude-mcp.png)

To connect it, add this to Claude Desktop's config file (Settings → Developer → Edit Config):

```json
"mcpServers": {
  "weather": {
    "command": "/full/path/to/weather-agent/.venv/bin/python",
    "args": ["/full/path/to/weather-agent/mcp_server/weather_server.py"]
  }
}
```

Then restart Claude Desktop.

---

## How to run it

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Keeping keys safe

No API keys are in this repository. The Gemini key and Telegram token are saved in n8n's credentials, and `.env` is listed in `.gitignore`.

---

## What I learned

- How APIs work: requests, parameters, JSON and status codes
- Using two APIs together (city name → coordinates → temperature)
- Building an automation in n8n with webhooks, conditions and an AI step
- Fixing real errors, such as a 429 error from OpenAI, which I solved by switching to Gemini
- The difference between a fixed workflow (n8n) and an AI agent that chooses when to use a tool (MCP)
