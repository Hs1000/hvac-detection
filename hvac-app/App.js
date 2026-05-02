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

const API_URL = "http://192.168.1.2:8000/alerts?file=test.csv";

export default function App() {
  const [alert, setAlert] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchAlert = async () => {
    setLoading(true);
    try {
      const res = await axios.get(API_URL);

      if (res.data.alert) {
        setAlert(res.data.alert);
      } else {
        setAlert(null);
      }
    } catch (err) {
      console.log("Error:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAlert();
  }, []);

  const getColor = () => {
    if (!alert) return "gray";
    if (alert.severity === "CRITICAL") return "#e53935";
    if (alert.severity === "WARNING") return "#fb8c00";
    return "#43a047";
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" />
        <Text>Loading system status...</Text>
      </View>
    );
  }

  return (
    <ScrollView contentContainerStyle={styles.container}>
      {!alert ? (
        <Text style={styles.noAlert}>✅ No active alerts</Text>
      ) : (
        <View style={[styles.card, { borderColor: getColor() }]}>
          <Text style={[styles.severity, { color: getColor() }]}>
            {alert.severity}
          </Text>

          <Text style={styles.system}>
            HVAC System {alert.system}
          </Text>

          <Text style={styles.section}>📍 Explanation</Text>
          <Text style={styles.text}>{alert.explanation}</Text>

          <Text style={styles.section}>📊 Confidence</Text>
          <Text style={styles.text}>
            {(alert.confidence * 100).toFixed(2)}%
          </Text>

          <Text style={styles.section}>⚠️ Issues</Text>
          {alert.issues.map((issue, idx) => (
            <Text key={idx} style={styles.issue}>
              • {issue}
            </Text>
          ))}
        </View>
      )}

      <TouchableOpacity style={styles.button} onPress={fetchAlert}>
        <Text style={styles.buttonText}>🔄 Refresh</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    padding: 20,
    marginTop: 50,
  },
  center: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
  },
  card: {
    borderWidth: 3,
    borderRadius: 12,
    padding: 20,
    backgroundColor: "#fff",
  },
  severity: {
    fontSize: 32,
    fontWeight: "bold",
  },
  system: {
    fontSize: 18,
    marginVertical: 8,
  },
  section: {
    marginTop: 15,
    fontWeight: "bold",
  },
  text: {
    marginTop: 5,
    fontSize: 15,
  },
  issue: {
    marginTop: 5,
  },
  button: {
    marginTop: 20,
    backgroundColor: "#1976d2",
    padding: 12,
    borderRadius: 8,
    alignItems: "center",
  },
  buttonText: {
    color: "#fff",
    fontWeight: "bold",
  },
  noAlert: {
    fontSize: 18,
    textAlign: "center",
  },
});