import pandas as pd
import json
import time
from database import get_all_can_messages, get_all_dtc_codes, get_all_vehicle_events, save_vehicle_event, init_db
import random

# Forensic thresholds
THRESHOLDS = {
    "max_speed": 120,          # km/h — flag anything above
    "max_rpm": 5500,           # RPM — flag excessive revving
    "min_battery": 11.8,       # Volts — flag low battery
    "max_coolant_temp": 105,   # Celsius — flag overheating
    "min_oil_pressure": 25,    # PSI — flag low oil pressure
    "max_brake_pressure": 90,  # % — flag hard braking
    "anomaly_threshold": 5,    # Number of anomalies before flagging
}

def simulate_vehicle_events():
    """Simulate vehicle event data for analysis."""
    print("\n[*] Simulating vehicle event data...")
    base_time = time.time() - 7200  # 2 hours ago
    events = []

    # Normal driving events
    for i in range(50):
        speed = random.randint(0, 140)
        flag = "OVERSPEED" if speed > THRESHOLDS["max_speed"] else None
        save_vehicle_event("speed", speed, "km/h", base_time + (i * 60), flag)
        events.append({"type": "speed", "value": speed, "flag": flag})

    # RPM events
    for i in range(50):
        rpm = random.randint(800, 7000)
        flag = "HIGH_RPM" if rpm > THRESHOLDS["max_rpm"] else None
        save_vehicle_event("rpm", rpm, "rpm", base_time + (i * 60), flag)
        events.append({"type": "rpm", "value": rpm, "flag": flag})

    # Braking events
    for i in range(20):
        brake = round(random.uniform(0, 100), 2)
        flag = "HARD_BRAKING" if brake > THRESHOLDS["max_brake_pressure"] else None
        save_vehicle_event("brake_pressure", brake, "%", base_time + (i * 180), flag)
        events.append({"type": "brake", "value": brake, "flag": flag})

    # Battery events
    for i in range(10):
        voltage = round(random.uniform(11.0, 14.8), 2)
        flag = "LOW_BATTERY" if voltage < THRESHOLDS["min_battery"] else None
        save_vehicle_event("battery_voltage", voltage, "V", base_time + (i * 360), flag)
        events.append({"type": "battery", "value": voltage, "flag": flag})

    print(f"[+] {len(events)} vehicle events simulated and saved.")
    return events

def analyze_can_messages():
    """Analyze CAN bus messages for anomalies."""
    print("\n[*] Analyzing CAN bus messages...")
    messages = get_all_can_messages()

    if not messages:
        print("[!] No CAN messages found in database.")
        return {}

    total = len(messages)
    anomalies = [m for m in messages if m["decoded_signal"] and "[ANOMALY]" in m["decoded_signal"]]
    normal = total - len(anomalies)

    # Analyze arbitration ID distribution
    id_counts = {}
    for msg in messages:
        arb_id = msg["arbitration_id"]
        id_counts[arb_id] = id_counts.get(arb_id, 0) + 1

    # Find most frequent IDs
    sorted_ids = sorted(id_counts.items(), key=lambda x: x[1], reverse=True)

    print(f"[+] Total CAN messages analyzed: {total}")
    print(f"[+] Normal messages: {normal}")
    print(f"[!] Anomalous messages: {len(anomalies)}")
    print(f"\n[*] Top 5 most frequent CAN IDs:")
    for arb_id, count in sorted_ids[:5]:
        print(f"    {arb_id}: {count} messages")

    return {
        "total": total,
        "normal": normal,
        "anomalies": len(anomalies),
        "top_ids": sorted_ids[:5],
        "anomaly_details": [dict(a) for a in anomalies[:5]]
    }

def analyze_dtc_codes():
    """Analyze OBD-II diagnostic trouble codes."""
    print("\n[*] Analyzing OBD-II Diagnostic Trouble Codes...")
    dtcs = get_all_dtc_codes()

    if not dtcs:
        print("[!] No DTC codes found in database.")
        return {}

    severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "UNKNOWN": 0}
    system_counts = {}
    critical_codes = []

    for dtc in dtcs:
        severity = dtc["severity"] or "UNKNOWN"
        severity_counts[severity] = severity_counts.get(severity, 0) + 1

        system = dtc["system"] or "Unknown"
        system_counts[system] = system_counts.get(system, 0) + 1

        if severity == "CRITICAL":
            critical_codes.append(dict(dtc))

    print(f"[+] Total DTCs found: {len(dtcs)}")
    print(f"\n[*] By Severity:")
    for severity, count in severity_counts.items():
        if count > 0:
            icon = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🟢"}.get(severity, "⚪")
            print(f"    {icon} {severity}: {count}")

    print(f"\n[*] By System:")
    for system, count in sorted(system_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"    {system}: {count}")

    if critical_codes:
        print(f"\n[!] CRITICAL Issues Requiring Immediate Attention:")
        for code in critical_codes:
            print(f"    🔴 {code['code']} — {code['description']}")

    return {
        "total": len(dtcs),
        "severity_counts": severity_counts,
        "system_counts": system_counts,
        "critical_codes": critical_codes
    }

def analyze_vehicle_events():
    """Analyze vehicle events for forensic flags."""
    print("\n[*] Analyzing vehicle events...")
    events = get_all_vehicle_events()

    if not events:
        print("[!] No vehicle events found.")
        return {}

    flagged = [e for e in events if e["flag"]]
    speed_events = [e for e in events if e["event_type"] == "speed"]
    rpm_events = [e for e in events if e["event_type"] == "rpm"]

    max_speed = max((e["value"] for e in speed_events), default=0)
    avg_speed = sum(e["value"] for e in speed_events) / len(speed_events) if speed_events else 0
    max_rpm = max((e["value"] for e in rpm_events), default=0)

    print(f"[+] Total events analyzed: {len(events)}")
    print(f"[!] Flagged events: {len(flagged)}")
    print(f"\n[*] Speed Analysis:")
    print(f"    Max Speed: {max_speed:.1f} km/h")
    print(f"    Avg Speed: {avg_speed:.1f} km/h")
    print(f"    Overspeed incidents: {sum(1 for e in speed_events if e['flag'])}")
    print(f"\n[*] Engine Analysis:")
    print(f"    Max RPM: {max_rpm:.0f}")
    print(f"    High RPM incidents: {sum(1 for e in rpm_events if e['flag'])}")

    if flagged:
        print(f"\n[!] Forensic Flags Detected:")
        flag_types = {}
        for e in flagged:
            flag_types[e["flag"]] = flag_types.get(e["flag"], 0) + 1
        for flag, count in flag_types.items():
            print(f"    ⚠️  {flag}: {count} incidents")

    return {
        "total_events": len(events),
        "flagged_events": len(flagged),
        "max_speed": max_speed,
        "avg_speed": avg_speed,
        "max_rpm": max_rpm,
        "flags": {e["flag"]: 0 for e in flagged}
    }

def run_full_analysis():
    """Run complete forensic analysis."""
    print("\n" + "="*60)
    print("   VEHICLE FORENSICS — FULL ANALYSIS REPORT")
    print("="*60)

    simulate_vehicle_events()
    can_results = analyze_can_messages()
    dtc_results = analyze_dtc_codes()
    event_results = analyze_vehicle_events()

    print("\n" + "="*60)
    print("[✓] Full forensic analysis complete!")
    print("="*60)

    return {
        "can_analysis": can_results,
        "dtc_analysis": dtc_results,
        "event_analysis": event_results
    }

if __name__ == "__main__":
    init_db()
    results = run_full_analysis()
