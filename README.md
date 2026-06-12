# 🚗 Vehicle Forensics Toolkit

A Python-based digital forensic analysis toolkit for vehicles. Simulates, extracts, and analyzes data from vehicle electronic systems including CAN bus networks, OBD-II diagnostic codes, and event data — then generates a professional PDF forensic report.

---

## 📸 What It Does

- Simulates realistic CAN bus network traffic including anomalous activity
- Scans and decodes OBD-II Diagnostic Trouble Codes (DTCs) with severity ratings
- Analyzes vehicle events (speed, RPM, braking, battery) and flags forensic incidents
- Generates a professional multi-page PDF forensic report with findings and recommendations

---

## 🧠 Background

Modern vehicles are essentially computers on wheels. Every action — acceleration, braking, steering — is recorded by electronic control units (ECUs) and transmitted across the CAN bus network. This toolkit demonstrates how digital forensic investigators can extract and analyze this data for:

- Accident reconstruction
- Criminal investigations
- Insurance fraud detection
- Automotive cybersecurity research
- Unauthorized ECU tampering detection

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3 |
| CAN Bus | python-can |
| Data Analysis | pandas |
| PDF Generation | fpdf2 |
| Database | SQLite |
| Interface | CLI (argparse) |

---

## 📁 Project Structure
---

## ⚙️ Installation

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/vehicle-forensics.git
cd vehicle-forensics
```

### 2. Install dependencies
```bash
pip3 install -r requirements.txt
```

---

## 🚀 Usage

### Run the full forensic pipeline
```bash
python3 main.py full
```

### Simulate vehicle data only
```bash
python3 main.py simulate --normal 100 --anomalous 20 --dtcs 10
```

### Run forensic analysis only
```bash
python3 main.py analyze
```

### Generate PDF report only
```bash
python3 main.py report --output my_report.pdf
```

### Reset the database
```bash
python3 main.py reset
```

---

## 🔍 Forensic Capabilities

### CAN Bus Analysis
- Captures and stores CAN bus messages with arbitration IDs
- Detects anomalous messages including unauthorized OBD-II queries and ECU reprogramming attempts
- Identifies suspicious arbitration IDs (0x7DF, 0x7E0, 0x7E8)
- Ranks most frequent CAN IDs for traffic pattern analysis

### OBD-II Diagnostic Analysis
- Decodes 60+ real-world DTC codes across Powertrain, Body, Chassis and Network systems
- Severity classification: CRITICAL, HIGH, MEDIUM, LOW
- Flags critical issues requiring immediate forensic attention
- System breakdown: Engine, ABS, Transmission, Network, Emissions and more

### Vehicle Event Analysis
Forensic thresholds monitored:
- Overspeed: > 120 km/h
- High RPM: > 5,500 RPM
- Hard Braking: > 90% brake pressure
- Low Battery: < 11.8V

### PDF Report
A professional 6-page forensic report including:
- Title page with case reference number
- Executive summary with overall risk level
- CAN bus anomaly details
- Complete DTC listing with severity badges
- Flagged events log
- Forensic conclusions and recommendations

---

## 📊 Sample Output
---

## 🔒 Disclaimer

This toolkit is developed strictly for educational and forensic research purposes. All vehicle data used is simulated. Do not use this toolkit on any vehicle without explicit authorisation from the owner.

---

## 📚 References

- SAE International — CAN Bus Standards
- OBD-II DTC Reference Database
- python-can Documentation: https://python-can.readthedocs.io
- NIST Digital Forensics Guidelines
- Berla iVe Vehicle Forensics Framework

---

## 👤 Author

**Osbert123** — CY384 Cybersecurity Lab Work II
Topic: Vehicle Forensics

---

## 📄 License

This project is for academic purposes.
