import random
import time
from database import save_dtc_code, init_db

# Comprehensive OBD-II DTC database
DTC_DATABASE = {
    # Powertrain codes (P)
    "P0001": ("Fuel Volume Regulator Control Circuit Open", "HIGH", "Fuel System"),
    "P0011": ("Camshaft Position Timing Over-Advanced Bank 1", "MEDIUM", "Engine"),
    "P0016": ("Crankshaft/Camshaft Timing Misalignment", "HIGH", "Engine"),
    "P0030": ("HO2S Heater Control Circuit Bank 1 Sensor 1", "MEDIUM", "Emissions"),
    "P0068": ("MAP/MAF Throttle Position Correlation", "HIGH", "Engine"),
    "P0100": ("Mass Air Flow Circuit Malfunction", "HIGH", "Engine"),
    "P0101": ("Mass Air Flow Circuit Range/Performance", "MEDIUM", "Engine"),
    "P0110": ("Intake Air Temperature Circuit Malfunction", "MEDIUM", "Engine"),
    "P0120": ("Throttle Position Sensor Circuit Malfunction", "HIGH", "Engine"),
    "P0128": ("Coolant Temperature Below Thermostat Regulating Temperature", "LOW", "Cooling"),
    "P0130": ("O2 Sensor Circuit Malfunction Bank 1 Sensor 1", "MEDIUM", "Emissions"),
    "P0171": ("System Too Lean Bank 1", "MEDIUM", "Fuel System"),
    "P0172": ("System Too Rich Bank 1", "MEDIUM", "Fuel System"),
    "P0200": ("Injector Circuit Malfunction", "HIGH", "Fuel System"),
    "P0217": ("Engine Coolant Over Temperature Condition", "CRITICAL", "Cooling"),
    "P0300": ("Random/Multiple Cylinder Misfire Detected", "HIGH", "Engine"),
    "P0301": ("Cylinder 1 Misfire Detected", "HIGH", "Engine"),
    "P0302": ("Cylinder 2 Misfire Detected", "HIGH", "Engine"),
    "P0303": ("Cylinder 3 Misfire Detected", "HIGH", "Engine"),
    "P0304": ("Cylinder 4 Misfire Detected", "HIGH", "Engine"),
    "P0320": ("Ignition/Distributor Engine Speed Input Circuit", "HIGH", "Ignition"),
    "P0325": ("Knock Sensor Circuit Malfunction Bank 1", "MEDIUM", "Engine"),
    "P0340": ("Camshaft Position Sensor Circuit Malfunction", "HIGH", "Engine"),
    "P0400": ("Exhaust Gas Recirculation Flow Malfunction", "LOW", "Emissions"),
    "P0420": ("Catalyst System Efficiency Below Threshold Bank 1", "MEDIUM", "Emissions"),
    "P0440": ("Evaporative Emission Control System Malfunction", "LOW", "Emissions"),
    "P0500": ("Vehicle Speed Sensor Malfunction", "HIGH", "ABS/Speed"),
    "P0505": ("Idle Control System Malfunction", "MEDIUM", "Engine"),
    "P0600": ("Serial Communication Link Malfunction", "CRITICAL", "Electronics"),
    "P0700": ("Transmission Control System Malfunction", "HIGH", "Transmission"),
    "P0715": ("Input/Turbine Speed Sensor Circuit Malfunction", "HIGH", "Transmission"),
    "P0730": ("Incorrect Gear Ratio", "HIGH", "Transmission"),

    # Body codes (B)
    "B0001": ("Driver Frontal Stage 1 Deployment Control", "CRITICAL", "Airbag"),
    "B0002": ("Driver Frontal Stage 2 Deployment Control", "CRITICAL", "Airbag"),
    "B0010": ("Passenger Frontal Stage 1 Deployment Control", "CRITICAL", "Airbag"),
    "B0020": ("Side Deployment Control", "CRITICAL", "Airbag"),
    "B0051": ("Steering Wheel Controls Circuit", "LOW", "Body"),
    "B0080": ("HVAC Control Module", "LOW", "Climate"),
    "B1000": ("ECU Malfunction", "CRITICAL", "Electronics"),
    "B1001": ("Option Configuration Error", "MEDIUM", "Electronics"),
    "B1004": ("Close Panel Obstruct Detect During Power Up", "LOW", "Body"),

    # Chassis codes (C)
    "C0020": ("Right Rear Wheel Speed Sensor Malfunction", "HIGH", "ABS"),
    "C0021": ("Right Rear Wheel Speed Sensor Range", "HIGH", "ABS"),
    "C0025": ("Left Rear Wheel Speed Sensor Malfunction", "HIGH", "ABS"),
    "C0035": ("Left Front Wheel Speed Sensor Malfunction", "HIGH", "ABS"),
    "C0040": ("Right Front Wheel Speed Sensor Malfunction", "HIGH", "ABS"),
    "C0110": ("Pump Motor Circuit Malfunction", "HIGH", "ABS"),
    "C0121": ("Valve Relay Circuit Malfunction", "HIGH", "ABS"),
    "C0161": ("ABS/TCS Brake Switch Circuit Malfunction", "MEDIUM", "ABS"),
    "C0200": ("Right Front Wheel Speed Circuit Malfunction", "HIGH", "ABS"),
    "C0265": ("EBCM Relay Circuit Open", "HIGH", "ABS"),

    # Network codes (U)
    "U0001": ("High Speed CAN Communication Bus", "CRITICAL", "Network"),
    "U0010": ("Medium Speed CAN Communication Bus", "HIGH", "Network"),
    "U0073": ("Control Module Communication Bus Off", "CRITICAL", "Network"),
    "U0100": ("Lost Communication with ECM/PCM", "CRITICAL", "Network"),
    "U0101": ("Lost Communication with TCM", "HIGH", "Network"),
    "U0121": ("Lost Communication with ABS Control Module", "HIGH", "Network"),
    "U0155": ("Lost Communication with Instrument Panel", "MEDIUM", "Network"),
    "U0401": ("Invalid Data Received from ECM/PCM", "HIGH", "Network"),
}

def parse_dtc(code):
    """Parse a single DTC code and return its details."""
    code = code.upper().strip()
    if code in DTC_DATABASE:
        description, severity, system = DTC_DATABASE[code]
        return {
            "code": code,
            "description": description,
            "severity": severity,
            "system": system
        }
    return {
        "code": code,
        "description": "Unknown DTC Code",
        "severity": "UNKNOWN",
        "system": "Unknown"
    }

def simulate_dtc_scan(num_codes=10):
    """Simulate an OBD-II diagnostic scan."""
    print("\n[*] Initiating OBD-II Diagnostic Scan...")
    print("[*] Connecting to vehicle ECU via OBD-II port...")
    time.sleep(0.5)
    print("[+] Connection established!")
    print("[*] Scanning for Diagnostic Trouble Codes...\n")

    # Pick random mix of codes including some critical ones
    all_codes = list(DTC_DATABASE.keys())
    critical_codes = [c for c in all_codes if DTC_DATABASE[c][1] == "CRITICAL"]
    normal_codes = [c for c in all_codes if DTC_DATABASE[c][1] != "CRITICAL"]

    selected_codes = random.sample(critical_codes, min(2, len(critical_codes)))
    selected_codes += random.sample(normal_codes, min(num_codes - 2, len(normal_codes)))

    results = []
    for code in selected_codes:
        dtc = parse_dtc(code)
        save_dtc_code(
            code=dtc["code"],
            description=dtc["description"],
            severity=dtc["severity"],
            system=dtc["system"]
        )
        results.append(dtc)

        severity_icon = {
            "CRITICAL": "🔴",
            "HIGH": "🟠",
            "MEDIUM": "🟡",
            "LOW": "🟢",
            "UNKNOWN": "⚪"
        }.get(dtc["severity"], "⚪")

        print(f"  {severity_icon} [{dtc['severity']:8}] {dtc['code']} - {dtc['description']}")
        print(f"             System: {dtc['system']}")

    print(f"\n[+] Scan complete! {len(results)} DTCs found and saved.")
    return results

def get_severity_summary(dtcs):
    """Summarize DTCs by severity."""
    summary = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "UNKNOWN": 0}
    for dtc in dtcs:
        severity = dtc.get("severity", "UNKNOWN")
        summary[severity] = summary.get(severity, 0) + 1
    return summary

if __name__ == "__main__":
    init_db()
    dtcs = simulate_dtc_scan(10)
    summary = get_severity_summary(dtcs)
    print("\n[*] Severity Summary:")
    for severity, count in summary.items():
        if count > 0:
            print(f"    {severity}: {count}")
