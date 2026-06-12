from fpdf import FPDF
import time
from database import get_all_can_messages, get_all_dtc_codes, get_all_vehicle_events, init_db
from analyzer import analyze_can_messages, analyze_dtc_codes, analyze_vehicle_events

class ForensicReport(FPDF):
    def __init__(self):
        super().__init__()
        self.report_time = time.strftime("%Y-%m-%d %H:%M:%S")
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        self.set_fill_color(15, 15, 40)
        self.rect(0, 0, 210, 18, 'F')
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(255, 255, 255)
        self.set_y(5)
        self.cell(0, 8, "VEHICLE FORENSICS TOOLKIT - CONFIDENTIAL FORENSIC REPORT", align="C")
        self.set_text_color(0, 0, 0)
        self.ln(14)

    def footer(self):
        self.set_y(-14)
        self.set_fill_color(15, 15, 40)
        self.rect(0, 283, 210, 15, 'F')
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(255, 255, 255)
        self.cell(0, 10, f"Generated: {self.report_time}  |  Page {self.page_no()}  |  FOR FORENSIC USE ONLY", align="C")
        self.set_text_color(0, 0, 0)

    def section_title(self, title):
        self.ln(4)
        self.set_fill_color(15, 15, 40)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 12)
        self.cell(0, 9, f"  {title}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(3)

    def sub_title(self, title):
        self.set_fill_color(50, 80, 160)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 9)
        self.cell(0, 7, f"  {title}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(1)

    def info_row(self, label, value, highlight=False):
        self.set_fill_color(255, 235, 235) if highlight else self.set_fill_color(245, 248, 255)
        self.set_font("Helvetica", "B", 9)
        self.cell(70, 7, f"  {label}", fill=True, border=1)
        self.set_font("Helvetica", "", 9)
        self.cell(120, 7, f"  {value}", fill=highlight, border=1, new_x="LMARGIN", new_y="NEXT")

    def title_page(self):
        self.add_page()
        self.set_fill_color(15, 15, 40)
        self.rect(0, 18, 210, 70, 'F')
        self.set_y(30)
        self.set_font("Helvetica", "B", 26)
        self.set_text_color(255, 255, 255)
        self.cell(0, 12, "VEHICLE FORENSICS TOOLKIT", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(100, 180, 255)
        self.cell(0, 10, "Digital Forensic Analysis Report", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 10)
        self.set_text_color(200, 200, 200)
        self.cell(0, 8, "CAN Bus  |  OBD-II  |  Event Data Analysis", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.set_y(105)
        self.set_fill_color(240, 245, 255)
        self.set_draw_color(100, 130, 200)
        self.rect(25, 103, 160, 65, 'FD')
        self.set_y(110)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(15, 15, 40)
        self.cell(0, 8, "REPORT INFORMATION", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)
        info = [
            ("Report Type", "Digital Vehicle Forensic Analysis"),
            ("Classification", "CONFIDENTIAL"),
            ("Generated", time.strftime("%B %d, %Y at %H:%M:%S")),
            ("Analyst", "Vehicle Forensics Toolkit v1.0"),
            ("Case Reference", f"VF-{time.strftime('%Y%m%d-%H%M%S')}"),
        ]
        for label, value in info:
            self.set_x(35)
            self.set_font("Helvetica", "B", 9)
            self.cell(45, 7, f"{label}:", new_x="RIGHT", new_y="TOP")
            self.set_font("Helvetica", "", 9)
            self.cell(100, 7, value, new_x="LMARGIN", new_y="NEXT")
        self.ln(8)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.set_x(25)
        self.multi_cell(160, 5,
            "This report contains confidential forensic findings extracted from vehicle "
            "electronic systems. Intended solely for authorised forensic investigators. "
            "Unauthorised distribution is strictly prohibited.",
            align="C")

    def add_executive_summary(self, can_results, dtc_results, event_results):
        self.add_page()
        self.section_title("1. EXECUTIVE SUMMARY")
        critical_dtcs = dtc_results.get("severity_counts", {}).get("CRITICAL", 0)
        anomalous_can = can_results.get("anomalies", 0)
        total_flags = event_results.get("flagged_events", 0)
        risk_level = "CRITICAL" if critical_dtcs > 0 or anomalous_can > 10 else \
                     "HIGH" if total_flags > 20 else \
                     "MEDIUM" if total_flags > 10 else "LOW"
        risk_colors = {"CRITICAL": (220,50,50), "HIGH": (230,120,30), "MEDIUM": (200,180,0), "LOW": (50,160,50)}
        r, g, b = risk_colors.get(risk_level, (150,150,150))
        self.set_fill_color(r, g, b)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 13)
        self.cell(0, 11, f"  OVERALL RISK LEVEL: {risk_level}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(3)
        self.set_font("Helvetica", "", 9)
        summary = (
            f"This forensic analysis examined {can_results.get('total',0)} CAN bus messages, "
            f"{dtc_results.get('total',0)} OBD-II diagnostic trouble codes, and "
            f"{event_results.get('total_events',0)} vehicle events. "
            f"The analysis identified {anomalous_can} anomalous CAN messages, "
            f"{critical_dtcs} critical fault codes, and {total_flags} flagged driving events."
        )
        self.multi_cell(0, 6, summary)
        self.ln(4)
        self.sub_title("KEY METRICS")
        metrics = [
            ("CAN Messages Analyzed", str(can_results.get("total", 0)), False),
            ("Anomalous CAN Messages", str(can_results.get("anomalies", 0)), can_results.get("anomalies",0) > 0),
            ("Total DTC Codes Found", str(dtc_results.get("total", 0)), False),
            ("Critical DTC Codes", str(critical_dtcs), critical_dtcs > 0),
            ("Total Vehicle Events", str(event_results.get("total_events", 0)), False),
            ("Flagged Events", str(total_flags), total_flags > 0),
            ("Max Speed Recorded", f"{event_results.get('max_speed',0):.1f} km/h", event_results.get("max_speed",0) > 120),
            ("Max RPM Recorded", f"{event_results.get('max_rpm',0):.0f} RPM", event_results.get("max_rpm",0) > 5500),
        ]
        for label, value, highlight in metrics:
            self.info_row(label, value, highlight)

    def add_can_analysis(self, can_results):
        self.add_page()
        self.section_title("2. CAN BUS ANALYSIS")
        self.info_row("Total Messages", str(can_results.get("total", 0)))
        self.info_row("Normal Messages", str(can_results.get("normal", 0)))
        self.info_row("Anomalous Messages", str(can_results.get("anomalies", 0)), highlight=can_results.get("anomalies",0) > 0)
        self.ln(4)
        self.sub_title("TOP CAN ARBITRATION IDs")
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(200, 210, 240)
        self.cell(60, 7, "  Arbitration ID", fill=True, border=1)
        self.cell(40, 7, "  Count", fill=True, border=1)
        self.cell(90, 7, "  Assessment", fill=True, border=1, new_x="LMARGIN", new_y="NEXT")
        suspicious_ids = ["0x7DF", "0x7E0", "0x7E8"]
        for arb_id, count in can_results.get("top_ids", []):
            is_susp = arb_id in suspicious_ids
            self.set_fill_color(255, 235, 235) if is_susp else self.set_fill_color(248, 250, 255)
            self.set_font("Helvetica", "B" if is_susp else "", 9)
            self.cell(60, 7, f"  {arb_id}", fill=True, border=1)
            self.cell(40, 7, f"  {count}", fill=True, border=1)
            note = "SUSPICIOUS - ECU/OBD Access" if is_susp else "Normal"
            self.cell(90, 7, f"  {note}", fill=True, border=1, new_x="LMARGIN", new_y="NEXT")
        self.ln(4)
        if can_results.get("anomaly_details"):
            self.sub_title("ANOMALY DETAILS")
            for a in can_results.get("anomaly_details", [])[:5]:
                self.set_fill_color(255, 245, 245)
                self.set_font("Helvetica", "", 8)
                decoded = str(a.get("decoded_signal", "N/A"))[:80]
                self.cell(0, 6, f"  ID: {a.get('arbitration_id')}  |  {decoded}", fill=True, border=1, new_x="LMARGIN", new_y="NEXT")

    def add_dtc_analysis(self, dtc_results):
        self.add_page()
        self.section_title("3. OBD-II DIAGNOSTIC TROUBLE CODES")
        self.sub_title("SEVERITY BREAKDOWN")
        severity_counts = dtc_results.get("severity_counts", {})
        colors = {"CRITICAL":(220,50,50), "HIGH":(230,120,30), "MEDIUM":(200,180,0), "LOW":(50,160,50), "UNKNOWN":(150,150,150)}
        for severity, count in severity_counts.items():
            if count > 0:
                r, g, b = colors.get(severity, (150,150,150))
                self.set_fill_color(r, g, b)
                self.set_text_color(255, 255, 255)
                self.set_font("Helvetica", "B", 9)
                self.cell(40, 7, f"  {severity}", fill=True, border=1)
                self.set_fill_color(248, 250, 255)
                self.set_text_color(0, 0, 0)
                self.set_font("Helvetica", "", 9)
                self.cell(150, 7, f"  {count} code(s) detected", fill=True, border=1, new_x="LMARGIN", new_y="NEXT")
        self.ln(4)
        dtcs = get_all_dtc_codes()
        if dtcs:
            self.sub_title("COMPLETE DTC LISTING")
            self.set_font("Helvetica", "B", 9)
            self.set_fill_color(200, 210, 240)
            self.cell(22, 7, "  Code", fill=True, border=1)
            self.cell(22, 7, "  Sev.", fill=True, border=1)
            self.cell(30, 7, "  System", fill=True, border=1)
            self.cell(116, 7, "  Description", fill=True, border=1, new_x="LMARGIN", new_y="NEXT")
            for dtc in dtcs:
                is_crit = dtc["severity"] == "CRITICAL"
                r, g, b = colors.get(dtc["severity"] or "UNKNOWN", (150,150,150))
                self.set_fill_color(255, 235, 235) if is_crit else self.set_fill_color(248, 250, 255)
                self.set_font("Helvetica", "B" if is_crit else "", 8)
                self.cell(22, 6, f"  {dtc['code']}", fill=True, border=1)
                self.set_fill_color(r, g, b)
                self.set_text_color(255, 255, 255)
                self.cell(22, 6, f"  {dtc['severity'] or 'UNK'}", fill=True, border=1)
                self.set_text_color(0, 0, 0)
                self.set_fill_color(255, 235, 235) if is_crit else self.set_fill_color(248, 250, 255)
                self.cell(30, 6, f"  {(dtc['system'] or 'N/A')[:14]}", fill=True, border=1)
                desc = (dtc["description"] or "N/A")[:52]
                self.cell(116, 6, f"  {desc}", fill=True, border=1, new_x="LMARGIN", new_y="NEXT")

    def add_event_analysis(self, event_results):
        self.add_page()
        self.section_title("4. VEHICLE EVENT ANALYSIS")
        self.info_row("Total Events Recorded", str(event_results.get("total_events", 0)))
        self.info_row("Flagged Events", str(event_results.get("flagged_events", 0)), highlight=event_results.get("flagged_events",0)>0)
        self.info_row("Maximum Speed", f"{event_results.get('max_speed',0):.1f} km/h", highlight=event_results.get("max_speed",0)>120)
        self.info_row("Average Speed", f"{event_results.get('avg_speed',0):.1f} km/h")
        self.info_row("Maximum RPM", f"{event_results.get('max_rpm',0):.0f} RPM", highlight=event_results.get("max_rpm",0)>5500)
        self.ln(4)
        events = get_all_vehicle_events()
        flagged = [e for e in events if e["flag"]]
        if flagged:
            self.sub_title("FLAGGED EVENTS LOG")
            self.set_font("Helvetica", "B", 9)
            self.set_fill_color(200, 210, 240)
            self.cell(50, 7, "  Event Type", fill=True, border=1)
            self.cell(35, 7, "  Value", fill=True, border=1)
            self.cell(30, 7, "  Unit", fill=True, border=1)
            self.cell(75, 7, "  Flag", fill=True, border=1, new_x="LMARGIN", new_y="NEXT")
            for event in flagged[:20]:
                self.set_fill_color(255, 240, 240)
                self.set_font("Helvetica", "", 8)
                self.cell(50, 6, f"  {event['event_type']}", fill=True, border=1)
                self.cell(35, 6, f"  {event['value']:.2f}", fill=True, border=1)
                self.cell(30, 6, f"  {event['unit']}", fill=True, border=1)
                self.cell(75, 6, f"  {event['flag']}", fill=True, border=1, new_x="LMARGIN", new_y="NEXT")

    def add_conclusions(self, can_results, dtc_results, event_results):
        self.add_page()
        self.section_title("5. FORENSIC CONCLUSIONS AND RECOMMENDATIONS")
        critical_dtcs = dtc_results.get("severity_counts", {}).get("CRITICAL", 0)
        anomalous_can = can_results.get("anomalies", 0)
        findings = []
        if anomalous_can > 0:
            findings.append(f"ANOMALOUS CAN ACTIVITY: {anomalous_can} suspicious messages detected, including potential ECU reprogramming attempts.")
        if critical_dtcs > 0:
            findings.append(f"CRITICAL FAULT CODES: {critical_dtcs} critical DTC codes identified indicating severe electronic system failures.")
        if event_results.get("max_speed", 0) > 120:
            findings.append(f"EXCESSIVE SPEED: Maximum recorded speed of {event_results.get('max_speed',0):.1f} km/h exceeds legal limits.")
        if event_results.get("max_rpm", 0) > 5500:
            findings.append(f"ENGINE STRESS: Maximum RPM of {event_results.get('max_rpm',0):.0f} indicates aggressive driving or tampering.")
        self.sub_title("KEY FINDINGS")
        self.ln(2)
        for i, finding in enumerate(findings, 1):
            self.set_fill_color(255, 245, 245)
            self.set_font("Helvetica", "", 9)
            clean = finding.replace(chr(8212), "-").replace(chr(8211), "-")
            self.multi_cell(190, 7, f"  {i}. {clean}", fill=True, border=1)
        self.ln(4)
        self.sub_title("RECOMMENDATIONS")
        self.ln(2)
        recommendations = [
            "Conduct deeper analysis of anomalous CAN messages to determine if ECU tampering occurred.",
            "Cross-reference critical DTC codes with vehicle maintenance records.",
            "Preserve all extracted data using forensically sound methods with hash verification.",
            "Correlate overspeed events with GPS data and traffic camera footage if available.",
            "Submit findings to a certified vehicle forensics expert for independent verification.",
        ]
        for i, rec in enumerate(recommendations, 1):
            self.set_fill_color(240, 248, 255)
            self.set_font("Helvetica", "", 9)
            self.multi_cell(190, 7, f"  {i}. {rec}", fill=True, border=1)

def generate_report(filename="vehicle_forensic_report.pdf"):
    print("\n[*] Generating forensic PDF report...")
    init_db()
    can_results = analyze_can_messages()
    dtc_results = analyze_dtc_codes()
    event_results = analyze_vehicle_events()
    pdf = ForensicReport()
    pdf.title_page()
    pdf.add_executive_summary(can_results, dtc_results, event_results)
    pdf.add_can_analysis(can_results)
    pdf.add_dtc_analysis(dtc_results)
    pdf.add_event_analysis(event_results)
    pdf.add_conclusions(can_results, dtc_results, event_results)
    pdf.output(filename)
    print(f"[+] Report saved to: {filename}")
    print(f"[+] Total pages: {pdf.page}")
    return filename

if __name__ == "__main__":
    generate_report()
