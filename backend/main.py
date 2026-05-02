from fastapi import FastAPI
from model import load_data, generate_alerts

app = FastAPI(title="HVAC Alert System")


@app.get("/")
def root():
    return {"message": "HVAC Alert System Running"}


@app.get("/alerts")
def get_alert(file: str = "data.csv"):
    df = load_data(file)
    alerts = generate_alerts(df)

    if not alerts:
        return {
            "alerts": [],
            "message": "No actionable alerts",
        }

    return {
        "alerts": alerts,
        "alert": alerts[0],
    }
