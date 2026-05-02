import React, { useEffect, useState } from "react";
import {
  View,
  Text,
  StyleSheet,
  ActivityIndicator,
  TouchableOpacity,
  ScrollView,
} from "react-native";
import axios from "axios";

const API_URL = "http://192.168.1.2:8000/alerts?file=data.csv";

type HvacAlert = {
  system: number;
  location: string;
  severity: "NORMAL" | "WARNING" | "CRITICAL" | "UNKNOWN" | string;
  issues: string[];
  confidence: number;
  anomaly_score?: number;
  should_alert: boolean;
  metrics: {
    temperature: number;
    airflow: number;
    vibration: number;
    pressure: number;
  };
  explanation?: string;
};

type AlertResponse = {
  alerts?: HvacAlert[];
  alert?: HvacAlert;
  message?: string;
};

export default function HomeScreen() {
  const [alerts, setAlerts] = useState<HvacAlert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchAlert = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await axios.get<AlertResponse>(API_URL);

      if (res.data.alerts) {
        setAlerts(res.data.alerts);
      } else if (res.data.alert) {
        setAlerts([res.data.alert]);
      } else {
        setAlerts([]);
      }
    } catch (err) {
      console.log("Error:", err);
      setAlerts([]);
      setError("Could not reach the HVAC backend. Check that FastAPI is running and that API_URL uses your computer's Wi-Fi IP address.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAlert();
  }, []);

  const getColor = (alert: HvacAlert) => {
    if (alert.severity === "CRITICAL") return "#e53935";
    if (alert.severity === "WARNING") return "#fb8c00";
    return "#43a047";
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color="#60a5fa" />
        <Text style={styles.loadingText}>Loading system status...</Text>
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={styles.container}>
      {error ? (
        <View style={styles.statusCard}>
          <Text style={styles.statusIcon}>!</Text>
          <Text style={styles.errorTitle}>Backend unavailable</Text>
          <Text style={styles.statusText}>{error}</Text>
          <Text style={styles.apiText}>{API_URL}</Text>
        </View>
      ) : alerts.length === 0 ? (
        <View style={styles.statusCard}>
          <Text style={styles.statusIcon}>✓</Text>
          <Text style={styles.noAlert}>No active alerts</Text>
          <Text style={styles.statusText}>HVAC system is operating normally.</Text>
        </View>
      ) : (
        alerts.map((alert) => (
          <View
            key={alert.system}
            style={[styles.card, { borderColor: getColor(alert) }]}
          >
            <Text style={[styles.severity, { color: getColor(alert) }]}>
              {alert.severity}
            </Text>

            <Text style={styles.system}>HVAC System {alert.system}</Text>
            <Text style={styles.location}>{alert.location}</Text>

            <Text style={styles.section}>📍 Explanation</Text>
            <Text style={styles.text}>
              {alert.explanation ?? "No explanation provided."}
            </Text>

            <Text style={styles.section}>📊 Confidence</Text>
            <Text style={styles.text}>{(alert.confidence * 100).toFixed(2)}%</Text>

            <Text style={styles.section}>⚠️ Issues</Text>
            {alert.issues.map((i: string, idx: number) => (
              <Text key={idx} style={styles.issue}>• {i}</Text>
            ))}
          </View>
        ))
      )}

      <TouchableOpacity style={styles.button} onPress={fetchAlert}>
        <Text style={styles.buttonText}>🔄 Refresh</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    padding: 20,
    paddingTop: 90,
    backgroundColor: "#0b1120",
  },
  center: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    backgroundColor: "#0b1120",
    padding: 20,
  },
  card: {
    borderWidth: 3,
    borderRadius: 12,
    padding: 20,
    marginBottom: 16,
    backgroundColor: "#f8fafc",
  },
  severity: {
    fontSize: 32,
    fontWeight: "bold",
  },
  system: {
    fontSize: 18,
    marginTop: 10,
  },
  location: {
    color: "#0f172a",
    fontSize: 18,
    fontWeight: "700",
    marginTop: 4,
  },
  section: {
    marginTop: 15,
    fontWeight: "bold",
    color: "#111827",
  },
  text: {
    marginTop: 5,
    color: "#1f2937",
    lineHeight: 21,
  },
  issue: {
    color: "#1f2937",
    marginTop: 5,
    lineHeight: 21,
  },
  button: {
    marginTop: 20,
    backgroundColor: "#2563eb",
    padding: 12,
    borderRadius: 8,
    alignItems: "center",
  },
  buttonText: {
    color: "#fff",
    fontWeight: "bold",
  },
  noAlert: {
    color: "#f8fafc",
    fontSize: 24,
    fontWeight: "700",
    textAlign: "center",
  },
  statusCard: {
    alignItems: "center",
    borderWidth: 1,
    borderColor: "#334155",
    borderRadius: 12,
    padding: 20,
    backgroundColor: "#111827",
  },
  statusIcon: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: "#16a34a",
    color: "#fff",
    fontSize: 30,
    fontWeight: "800",
    textAlign: "center",
    lineHeight: 44,
    marginBottom: 12,
  },
  errorTitle: {
    color: "#fca5a5",
    fontSize: 24,
    fontWeight: "700",
    textAlign: "center",
  },
  statusText: {
    color: "#cbd5e1",
    fontSize: 15,
    lineHeight: 22,
    marginTop: 8,
    textAlign: "center",
  },
  apiText: {
    color: "#93c5fd",
    fontSize: 12,
    marginTop: 12,
    textAlign: "center",
  },
  loadingText: {
    color: "#e5e7eb",
    marginTop: 12,
  },
});
