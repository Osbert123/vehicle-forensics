import argparse
import time
import os
import sys
from database import init_db
from can_simulator import simulate_normal_traffic, simulate_anomalous_traffic, save_can_log
from obd_parser import simulate_dtc_scan
from analyzer import run_full_analysis
from report import generate_report

BANNER = """
╔══════════════════════════════════════════════════════════════╗
║           VEHICLE FORENSICS TOOLKIT  v1.0                   ║
║      CAN Bus | OBD-II | Event Data | Forensic Reports       ║
║                  For Forensic Use Only                       ║
╚══════════════════════════════════════════════════════════════╝
"""

def print_banner():
    print(BANNER)

def cmd_simulate(args):
    print("\n[*] Starting vehicle data simulation...")
    init_db()
    normal = simulate_normal_traffic(args.normal)
    anomalous = simulate_anomalous_traffic(args.anomalous)
    all_messages = normal + anomalous
    all_messages.sort(key=lambda x: x['timestamp'])
    save_can_log(all_messages)
    dtcs = simulate_dtc_scan(args.dtcs)
    print(f"\n[+] Simulation complete!")
    print(f"    CAN Messages: {len(all_messages)}")
    print(f"    DTC Codes: {len(dtcs)}")

def cmd_analyze(args):
    print("\n[*] Running forensic analysis...")
    init_db()
    results = run_full_analysis()
    if results:
        print("\n[+] Analysis complete!")

def cmd_report(args):
    print("\n[*] Generating forensic report...")
    init_db()
    filename = args.output or f"forensic_report_{time.strftime('%Y%m%d_%H%M%S')}.pdf"
    generate_report(filename)
    print(f"\n[+] Report ready: {filename}")

def cmd_full(args):
    print("\n[*] Running full forensic pipeline...")
    init_db()

    # Step 1: Simulate
    print("\n[STEP 1/3] Simulating vehicle data...")
    normal = simulate_normal_traffic(100)
    anomalous = simulate_anomalous_traffic(20)
    all_messages = normal + anomalous
    all_messages.sort(key=lambda x: x['timestamp'])
    save_can_log(all_messages)
    simulate_dtc_scan(10)

    # Step 2: Analyze
    print("\n[STEP 2/3] Running analysis...")
    run_full_analysis()

    # Step 3: Report
    print("\n[STEP 3/3] Generating report...")
    filename = f"forensic_report_{time.strftime('%Y%m%d_%H%M%S')}.pdf"
    generate_report(filename)

    print("\n" + "="*60)
    print("[+] FULL FORENSIC PIPELINE COMPLETE!")
    print(f"[+] Report: {filename}")
    print("="*60)

def cmd_reset(args):
    confirm = input("\n[!] This will delete all forensic data. Type YES to confirm: ")
    if confirm.strip() == "YES":
        if os.path.exists("forensics.db"):
            os.remove("forensics.db")
            print("[+] Database cleared.")
        init_db()
        print("[+] Fresh database initialized.")
    else:
        print("[-] Reset cancelled.")

def main():
    print_banner()

    parser = argparse.ArgumentParser(
        description="Vehicle Forensics Toolkit - Digital forensic analysis for vehicles",
        formatter_class=argparse.RawTextHelpFormatter
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # simulate command
    sim_parser = subparsers.add_parser("simulate", help="Simulate vehicle CAN bus and OBD-II data")
    sim_parser.add_argument("--normal", type=int, default=100, help="Number of normal CAN messages (default: 100)")
    sim_parser.add_argument("--anomalous", type=int, default=20, help="Number of anomalous CAN messages (default: 20)")
    sim_parser.add_argument("--dtcs", type=int, default=10, help="Number of DTC codes to simulate (default: 10)")

    # analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Run forensic analysis on collected data")

    # report command
    report_parser = subparsers.add_parser("report", help="Generate PDF forensic report")
    report_parser.add_argument("--output", type=str, help="Output filename (default: auto-generated)")

    # full command
    full_parser = subparsers.add_parser("full", help="Run full pipeline: simulate + analyze + report")

    # reset command
    reset_parser = subparsers.add_parser("reset", help="Reset the forensics database")

    args = parser.parse_args()

    if args.command == "simulate":
        cmd_simulate(args)
    elif args.command == "analyze":
        cmd_analyze(args)
    elif args.command == "report":
        cmd_report(args)
    elif args.command == "full":
        cmd_full(args)
    elif args.command == "reset":
        cmd_reset(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
