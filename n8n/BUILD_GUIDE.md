# Step 2: Heat-alert workflow in n8n

```
Webhook ──► HTTP Request ──► IF (temp > threshold?) ──true──► LLM ──► Email / Slack
 (city,      (Open-Meteo)                          └─false─► (nothing happens)
  lat, lon)
```

## 0. Start n8n

```bash
node -v          # needs Node.js 20 or newer. If missing: https://nodejs.org (LTS)
npx n8n          # first run takes a few minutes
```
Open http://localhost:5678, create the local owner account, then click **Create workflow**.

## 1. Webhook node (the trigger)
- HTTP Method: **POST**
- Path: `heat-alert`
- Respond: *Immediately* (fine for now)
- Copy the **Test URL**. It looks like `http://localhost:5678/webhook-test/heat-alert`

The JSON you send shows up inside the node's output under **`body`**, so later nodes read `$json.body.lat`, and so on.

## 2. HTTP Request node
- Method: GET
- URL: `https://api.open-meteo.com/v1/forecast`
- Turn on **Send Query Parameters** and add:

| Name | Value (switch the field to *Expression*) |
|---|---|
| latitude | `{{ $json.body.lat }}` |
| longitude | `{{ $json.body.lon }}` |
| current | `temperature_2m` |

## 3. IF node
- Value 1: `{{ $json.current.temperature_2m }}`
- Operator: **Number → is greater than**
- Value 2: `20` (your threshold)

Tip: Limerick in December won't pass 20°C. To test the "true" branch, send Mysuru, or set the threshold to 0 for a moment.

## 4. LLM node (on the **true** branch)
Add **Basic LLM Chain** and attach a chat model sub-node (OpenAI, Anthropic, Gemini or another provider you have a key for). Add the key in n8n's **Credentials**, not in the workflow itself, so it never ends up in an export or on GitHub.

Prompt (Expression):
```
Write a 2-sentence heat warning for {{ $('Webhook').item.json.body.city }}.
The current temperature is {{ $('HTTP Request').item.json.current.temperature_2m }}°C.
Be practical: hydration, shade, checking on older neighbours.
```
`$('Node name')` reads output from an earlier node, not just the previous one. That's worth knowing for the interview.

## 5. Send it
- **Slack** node (Send message), or **Gmail** node, or **Send Email** (SMTP)
- Message: `{{ $json.text }}` (the LLM chain's output field; check the node output if it's named differently)

## 6. Test from Postman
1. In n8n, click **Test workflow**. The webhook now waits for one request.
2. In Postman:
   - **POST** to the Test URL
   - Body → raw → JSON:
   ```json
   {"city": "Mysuru", "lat": 12.30, "lon": 76.64}
   ```
3. Watch each node light up green, and click a node to see its input and output JSON.

Same with curl:
```bash
curl -X POST http://localhost:5678/webhook-test/heat-alert \
  -H "Content-Type: application/json" \
  -d '{"city": "Mysuru", "lat": 12.30, "lon": 76.64}'
```

**Test URL vs Production URL:** `/webhook-test/` only works while you've clicked "Test workflow". After you **activate** the workflow, use `/webhook/heat-alert`.

## 7. Save your work for GitHub
- Take a screenshot of the whole canvas → `docs/screenshots/n8n-workflow.png`
- Menu (⋯) → **Download** → save as `n8n/heat-alert-workflow.json`. Open the file and check that no API key is in it. Credentials are stored separately, so there shouldn't be one, but check anyway.

## Common errors
| What you see | Likely cause |
|---|---|
| 404 from webhook | You didn't click "Test workflow", or you used `/webhook/` instead of `/webhook-test/` |
| HTTP Request: 400 | Latitude is empty. Check the expression is `$json.body.lat` and the field is set to Expression |
| IF always false | Temperature isn't above the threshold, or Value 1 is a string. Check the node's input panel |
| LLM 401 | Wrong or missing API key in Credentials |
