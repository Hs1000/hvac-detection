# HVAC AI Alert System

This project is a demo HVAC monitoring system with:

- A FastAPI backend that reads HVAC sensor CSV data.
- ML/rule-based alert detection for multiple HVAC systems.
- Alert severity, confidence, anomaly score, issue consolidation, and technician routing.
- Optional Hugging Face LLM explanations with a rule-based fallback.
- An Expo React Native mobile app that shows active alerts as cards.

## Project Structure

```text
hvac_ai_basic/
├── backend/
│   ├── main.py          # FastAPI routes
│   ├── model.py         # data loading, ML scoring, alert logic, locations
│   ├── data.csv         # multi-system demo data
│   └── test.csv         # single-system critical alert demo data
├── hvac-app/
│   ├── app/(tabs)/index.tsx  # mobile alert dashboard
│   ├── package.json
│   └── app.json
├── requirements.txt
└── README.md
```

## What The System Does

The backend:

- Loads HVAC sensor readings from CSV.
- Supports multiple systems using `system_id`, `unit_id`, `unit`, or `id`.
- Converts IDs like `HVAC_1` into numeric system IDs.
- Smooths sensor values per system.
- Computes baseline averages per HVAC unit.
- Detects sustained high temperature, low airflow, high vibration, low pressure, rapid temperature increase, and ML anomalies.
- Removes overlapping issues so alerts are easier to understand.
- Assigns severity: `NORMAL`, `WARNING`, or `CRITICAL`.
- Calculates confidence from rule evidence plus anomaly evidence.
- Adds exact technician routing locations.

The mobile app:

- Calls the backend `/alerts` endpoint.
- Shows multiple alert cards.
- Displays severity, HVAC system number, exact location, explanation, confidence, and issues.
- Shows a clear backend error if the API cannot be reached.

## System Routing

Routing is decided by the HVAC system ID in the sensor data.

In `backend/model.py`:

```python
SYSTEM_MAP = {
    1: "HVAC Unit 1 - North Wing",
    2: "HVAC Unit 2 - Assembly Line",
    3: "HVAC Unit 3 - Storage Area",
    4: "HVAC Unit 4 - Packaging Area",
    5: "HVAC Unit 5 - Server Room",
}
```

If the backend detects an issue on system `1`, the app tells the technician to go to:

```text
HVAC Unit 1 - North Wing
```

The issue list then tells the technician what to inspect:

- High vibration: inspect motor, blower, bearings, mounts, or imbalance.
- High temperature: inspect cooling performance, coils, refrigerant behavior, and thermostat demand.
- Airflow blockage: inspect filters, ducts, dampers, vents, and fan operation.
- Low pressure: inspect leaks, restrictions, or pressure sensor faults.

## Backend Setup

From the repo root:

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

If the virtual environment already exists, just activate it:

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic
source venv/bin/activate
```

## Run The Backend

For browser-only testing on the same machine:

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic/backend
../venv/bin/uvicorn main:app --reload
```

For phone testing with Expo Go, bind FastAPI to all network interfaces:

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic/backend
../venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
```

Your current app is configured to call:

```text
http://192.168.1.2:8000/alerts?file=data.csv
```

If your Mac's Wi-Fi IP changes, update `API_URL` in:

```text
hvac-app/app/(tabs)/index.tsx
```

Find your Mac Wi-Fi IP with:

```bash
ifconfig en0
```

Look for the `inet` value, for example:

```text
inet 192.168.1.2
```

## Backend API

Health check:

```bash
curl http://127.0.0.1:8000/
```

Single critical demo data:

```bash
curl "http://127.0.0.1:8000/alerts?file=test.csv"
```

Multi-system demo data:

```bash
curl "http://127.0.0.1:8000/alerts?file=data.csv"
```

Phone-facing URL:

```bash
curl "http://192.168.1.2:8000/alerts?file=data.csv"
```

Example response:

```json
{
  "alerts": [
    {
      "system": 1,
      "location": "HVAC Unit 1 - North Wing",
      "severity": "CRITICAL",
      "issues": [
        "Critical high vibration",
        "Unusual system behavior detected"
      ],
      "confidence": 0.96,
      "anomaly_score": -0.09,
      "should_alert": true,
      "metrics": {
        "temperature": 25.73,
        "airflow": 229.03,
        "vibration": 0.17,
        "pressure": 1.17
      },
      "explanation": "System shows abnormal behavior. Inspection recommended."
    }
  ],
  "alert": {
    "system": 1,
    "location": "HVAC Unit 1 - North Wing",
    "severity": "CRITICAL"
  }
}
```

`alerts` contains all active alerts. `alert` is the highest-priority alert kept for backward compatibility.

## Optional LLM Explanation

The backend can call Hugging Face if `HF_API_TOKEN` is set.

Create a local `.env` from the example file:

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic
cp .env.example .env
```

Then add your real token to `.env`.

Load `.env` into your terminal before starting the backend:

```bash
set -a
source .env
set +a
```

Or export the token directly:

```bash
export HF_API_TOKEN="your_huggingface_token"
```

The real `.env` file is ignored by Git so API keys are not committed.

Then start the backend:

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic/backend
../venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
```

If the token is missing or the LLM request fails, the backend returns a rule-based explanation instead of failing.

## Mobile App Setup

Install app dependencies:

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic/hvac-app
npm install
```

Run TypeScript and lint checks:

```bash
npx tsc --noEmit
npm run lint
```

Start Expo on the same Wi-Fi network:

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic/hvac-app
npx expo start --lan --clear
```

Then scan the QR code with Expo Go.

Use `--lan` for this project because the backend is local on your Mac. `--tunnel` only tunnels the Expo app bundle; your app still calls the backend at `192.168.1.2:8000`, so your phone and Mac should be on the same Wi-Fi.

## Run The Whole Project

Terminal 1: backend

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic/backend
../venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
```

Terminal 2: mobile app

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic/hvac-app
npx expo start --lan --clear
```

On your phone:

1. Connect to the same Wi-Fi as the Mac.
2. Open Expo Go.
3. Scan the LAN QR code.
4. The app should show alert cards with exact locations.

## Troubleshooting

If the app says backend unavailable:

1. Confirm FastAPI is running:

```bash
lsof -iTCP:8000 -sTCP:LISTEN -n -P
```

2. Test the backend locally:

```bash
curl "http://127.0.0.1:8000/alerts?file=data.csv"
```

3. Test the phone-facing URL:

```bash
curl "http://192.168.1.2:8000/alerts?file=data.csv"
```

4. Make sure `API_URL` in `hvac-app/app/(tabs)/index.tsx` matches your current Mac Wi-Fi IP.

If port `8000` is already in use:

```bash
lsof -iTCP:8000 -sTCP:LISTEN -n -P
kill <PID>
```

Then restart the backend.

If `npx expo start --tunnel` fails with `remote gone away`, use LAN:

```bash
npx expo start --lan --clear
```

## Verification Commands

Backend syntax check:

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic
venv/bin/python -m py_compile backend/model.py backend/main.py
```

Frontend checks:

```bash
cd /Users/hardiksingh/Desktop/hvac_ai_basic/hvac-app
npx tsc --noEmit
npm run lint
```

API response check:

```bash
curl "http://127.0.0.1:8000/alerts?file=data.csv"
```
