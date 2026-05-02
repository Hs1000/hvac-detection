import pandas as pd
import os
import requests
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


SYSTEM_MAP = {
    1: "HVAC Unit 1 - North Wing",
    2: "HVAC Unit 2 - Assembly Line",
    3: "HVAC Unit 3 - Storage Area",
    4: "HVAC Unit 4 - Packaging Area",
    5: "HVAC Unit 5 - Server Room",
}


# -------------------------------
# LOAD DATA + SMOOTHING
# -------------------------------
def load_data(file_name="data.csv"):
    df = pd.read_csv(file_name)

    df.columns = df.columns.str.strip().str.lower()

    df = df.rename(columns={
        "temp": "temperature",
        "air_flow": "airflow",
        "vibe": "vibration",
        "press": "pressure",
        "id": "system_id",
        "unit_id": "system_id",
        "unit": "system_id"
    })

    if "system_id" not in df.columns:
        df["system_id"] = 1
    else:
        df["system_id"] = (
            df["system_id"]
            .astype(str)
            .str.extract(r"(\d+)", expand=False)
            .fillna("1")
            .astype(int)
        )

    df = df.ffill().bfill()

    # 🔥 smoothing to reduce noise
    for col in ["temperature", "airflow", "vibration", "pressure"]:
        df[col] = (
            df.groupby("system_id")[col]
            .transform(lambda values: values.rolling(3).mean().bfill())
        )

    return df


def get_system_location(system_id):
    return SYSTEM_MAP.get(system_id, f"System {system_id}")


# -------------------------------
# BASELINE
# -------------------------------
def compute_baseline(df):
    history = df.iloc[:-2] if len(df) > 2 else df

    return {
        "temp_mean": history["temperature"].mean(),
        "airflow_mean": history["airflow"].mean(),
        "vibration_mean": history["vibration"].mean(),
        "pressure_mean": history["pressure"].mean(),
    }


# -------------------------------
# TREND
# -------------------------------
def detect_trend(df, column, window=5):
    vals = df[column].tail(window).values
    if len(vals) < window:
        return 0
    return vals[-1] - vals[0]


def is_consistent_increase(df, col, window=4):
    vals = df[col].tail(window).values
    return all(x < y for x, y in zip(vals, vals[1:]))


# -------------------------------
# PERSISTENCE
# -------------------------------
def check_persistence(df, column, threshold, condition="high", window=5):
    recent = df.tail(window)

    if condition == "high":
        hits = (recent[column] > threshold).sum()
    else:
        hits = (recent[column] < threshold).sum()

    return hits >= 2


# -------------------------------
# ANOMALY DETECTION
# -------------------------------
def compute_anomaly_score(df):
    features = df[["temperature", "airflow", "vibration", "pressure"]]

    if len(features) < 5:
        df["anomaly_score"] = 0.0
        return df

    train = features.iloc[:-1]
    test = features.iloc[-1:]

    scaler = StandardScaler()
    train_scaled = scaler.fit_transform(train)
    test_scaled = scaler.transform(test)

    model = IsolationForest(contamination=0.1, random_state=42)
    model.fit(train_scaled)

    score = model.decision_function(test_scaled)[0]

    df["anomaly_score"] = 0.0
    df.loc[df.index[-1], "anomaly_score"] = score

    return df


# -------------------------------
# STRONG SINGLE SENSOR SIGNAL
# -------------------------------
def strong_single_signal(latest, baseline):
    if latest["temperature"] > baseline["temp_mean"] + 10:
        return "Critical high temperature"

    if latest["vibration"] > baseline["vibration_mean"] * 2:
        return "Critical high vibration"

    if latest["pressure"] < baseline["pressure_mean"] * 0.6:
        return "Critical low pressure"

    return None


# -------------------------------
# ISSUE DETECTION
# -------------------------------
def detect_issues(df, baseline):
    issues = []

    high_temp = check_persistence(df, "temperature", baseline["temp_mean"] + 5, "high")
    low_airflow = check_persistence(df, "airflow", baseline["airflow_mean"] * 0.7, "low")
    high_vibration = check_persistence(df, "vibration", baseline["vibration_mean"] * 1.5, "high")
    low_pressure = check_persistence(df, "pressure", baseline["pressure_mean"] * 0.8, "low")

    temp_trend = detect_trend(df, "temperature")

    if high_temp:
        issues.append("Sustained high temperature")

    if low_airflow:
        issues.append("Sustained low airflow")

    if high_vibration:
        issues.append("Sustained high vibration")

    if low_pressure:
        issues.append("Sustained low pressure")

    if high_temp and low_airflow:
        issues.append("Possible airflow blockage (temp ↑ + airflow ↓)")

    if temp_trend > 5 and is_consistent_increase(df, "temperature"):
        issues.append("Rapid temperature increase detected")

    return issues


# -------------------------------
# ISSUE CONSOLIDATION
# -------------------------------
def consolidate_issues(issues):
    unique = []

    for issue in issues:
        if issue not in unique:
            unique.append(issue)

    if "Possible airflow blockage (temp ↑ + airflow ↓)" in unique:
        unique = [
            issue for issue in unique
            if issue not in {
                "Sustained high temperature",
                "Sustained low airflow",
                "Rapid temperature increase detected",
                "Critical high temperature",
            }
        ]
        unique.insert(0, "Likely airflow blockage causing overheating")

    if "Critical high temperature" in unique and "Sustained high temperature" in unique:
        unique.remove("Sustained high temperature")

    if "Critical high temperature" in unique and "Rapid temperature increase detected" in unique:
        unique.remove("Rapid temperature increase detected")

    if "Critical high vibration" in unique and "Sustained high vibration" in unique:
        unique.remove("Sustained high vibration")

    if "Critical low pressure" in unique and "Sustained low pressure" in unique:
        unique.remove("Sustained low pressure")

    priority = {
        "Likely airflow blockage causing overheating": 0,
        "Critical high temperature": 1,
        "Critical high vibration": 2,
        "Critical low pressure": 3,
        "Sustained high temperature": 4,
        "Sustained low airflow": 5,
        "Sustained high vibration": 6,
        "Sustained low pressure": 7,
        "Rapid temperature increase detected": 8,
        "Unusual system behavior detected": 9,
    }

    return sorted(unique, key=lambda issue: priority.get(issue, 99))


def apply_severity_confidence_floor(severity, confidence):
    if severity == "CRITICAL":
        return max(confidence, 0.85)

    if severity == "WARNING":
        return max(confidence, 0.45)

    return confidence


# -------------------------------
# CONFIDENCE
# -------------------------------
def calculate_confidence(issues, anomaly_score):
    if not issues:
        return 0.0

    confidence = 0.35 + (0.12 * min(len(issues), 4))

    if any(issue.startswith("Critical") for issue in issues):
        confidence += 0.18

    if "Likely airflow blockage causing overheating" in issues:
        confidence += 0.25

    if "Unusual system behavior detected" in issues:
        confidence += 0.10

    if anomaly_score < -0.05:
        confidence += min(0.15, abs(anomaly_score))

    return max(0.0, min(0.99, confidence))


# -------------------------------
# SEVERITY
# -------------------------------
def assign_severity(issues):
    n = len(issues)

    if n == 0:
        return "NORMAL"

    if any(issue.startswith("Critical") for issue in issues):
        return "CRITICAL"

    if "Likely airflow blockage causing overheating" in issues and n >= 2:
        return "CRITICAL"

    if n >= 3:
        return "CRITICAL"

    if n == 2:
        return "WARNING"

    return "WARNING"


# -------------------------------
# FALLBACK EXPLANATION
# -------------------------------
def fallback_explanation(alert):
    issues = alert["issues"]

    if "Likely airflow blockage causing overheating" in issues:
        return "Airflow blockage is likely causing overheating. Check filters or fan."

    if "Critical high temperature" in issues:
        return "Temperature is critically high. Immediate cooling inspection required."

    return "System shows abnormal behavior. Inspection recommended."


# -------------------------------
# LLM (HF)
# -------------------------------
HF_API_TOKEN = os.getenv("HF_API_TOKEN")
API_URL = "https://api-inference.huggingface.co/models/google/flan-t5-base"

headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}


def generate_llm_explanation(alert):
    prompt = f"""
Explain HVAC issue:

Temp: {alert['metrics']['temperature']}
Airflow: {alert['metrics']['airflow']}
Vibration: {alert['metrics']['vibration']}
Pressure: {alert['metrics']['pressure']}

Issues: {', '.join(alert['issues'])}

What is happening and what should technician do?
"""

    payload = {"inputs": prompt, "parameters": {"max_new_tokens": 80}}

    for _ in range(2):
        try:
            r = requests.post(API_URL, headers=headers, json=payload, timeout=5)

            if r.status_code != 200:
                continue

            result = r.json()

            if isinstance(result, list):
                return result[0].get("generated_text", "")

            if isinstance(result, dict):
                return result.get("generated_text", "")

        except Exception:
            pass

    return fallback_explanation(alert)


# -------------------------------
# MAIN ALERT FUNCTION
# -------------------------------
def generate_alert(df):
    df = compute_anomaly_score(df)

    latest = df.iloc[-1]
    anomaly_score = latest["anomaly_score"]
    system_id = int(latest.get("system_id", 1))

    baseline = compute_baseline(df)

    issues = detect_issues(df, baseline)

    # 🔥 strong single-sensor override
    critical_signal = strong_single_signal(latest, baseline)
    if critical_signal:
        issues.append(critical_signal)

    # 🔥 multi-sensor gating
    if len(issues) == 1 and anomaly_score > -0.05:
        if "Critical" not in issues[0]:
            issues = []

    # anomaly signal
    if anomaly_score < -0.05:
        issues.append("Unusual system behavior detected")

    issues = consolidate_issues(issues)
    confidence = calculate_confidence(issues, anomaly_score)
    severity = assign_severity(issues)
    confidence = apply_severity_confidence_floor(severity, confidence)

    alert = {
        "system": system_id,
        "location": get_system_location(system_id),
        "severity": severity,
        "issues": issues if issues else ["System operating normally"],
        "confidence": float(confidence),
        "anomaly_score": float(anomaly_score),
        "should_alert": severity != "NORMAL",
        "metrics": {
            "temperature": float(latest["temperature"]),
            "airflow": float(latest["airflow"]),
            "vibration": float(latest["vibration"]),
            "pressure": float(latest["pressure"]),
        }
    }

    if alert["should_alert"]:
        explanation = generate_llm_explanation(alert)
        if not explanation:
            explanation = fallback_explanation(alert)
        alert["explanation"] = explanation

    return alert


def generate_alerts(df):
    alerts = []

    for system_id in sorted(df["system_id"].unique()):
        system_df = df[df["system_id"] == system_id].copy()
        alert = generate_alert(system_df)

        if alert["should_alert"]:
            alerts.append(alert)

    return sorted(
        alerts,
        key=lambda item: (
            0 if item["severity"] == "CRITICAL" else 1,
            -item["confidence"],
            item["system"],
        ),
    )
