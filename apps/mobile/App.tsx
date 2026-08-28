import { StatusBar } from "expo-status-bar";
import { SafeAreaView, StyleSheet, Text, View } from "react-native";

export default function App() {
  return (
    <SafeAreaView style={styles.safeArea}>
      <StatusBar style="dark" />
      <View style={styles.container}>
        <Text accessibilityRole="header" style={styles.brand}>
          HiPerCare
        </Text>
        <Text style={styles.eyebrow}>Foundation</Text>
        <Text accessibilityRole="header" style={styles.title}>
          Secure clinical workflows, designed for review.
        </Text>
        <Text style={styles.body}>
          Patient and clinician features remain disabled until identity, intended use, and
          offline-data policies are approved. Mobile authentication will use the system browser
          with OIDC and PKCE.
        </Text>
        <View style={styles.notice}>
          <Text style={styles.noticeText}>
            No protected health information is stored offline.
          </Text>
        </View>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: { flex: 1, backgroundColor: "#f5f8fa" },
  container: { flex: 1, justifyContent: "center", padding: 28 },
  brand: { color: "#123b56", fontSize: 20, fontWeight: "800", marginBottom: 64 },
  eyebrow: {
    color: "#176b78",
    fontSize: 12,
    fontWeight: "800",
    letterSpacing: 1.5,
    marginBottom: 12,
    textTransform: "uppercase",
  },
  title: {
    color: "#102d40",
    fontSize: 38,
    fontWeight: "800",
    letterSpacing: -1.5,
    lineHeight: 42,
  },
  body: { color: "#4b6575", fontSize: 17, lineHeight: 27, marginTop: 22 },
  notice: {
    backgroundColor: "#dceff0",
    borderRadius: 12,
    marginTop: 28,
    padding: 16,
  },
  noticeText: { color: "#174c55", fontSize: 14, fontWeight: "600", lineHeight: 20 },
});
