import random
import time
import json
from database import save_can_message, init_db

# Common CAN bus arbitration IDs and their meanings
CAN_SIGNALS = {
    "0x0C0": ("Engine RPM", lambda: random.randint(800, 6000)),
    "0x0D0": ("Vehicle Speed", lambda: random.randint(0, 200)),
    "0x110": ("Throttle Position", lambda: round(random.uniform(0, 100), 2)),
    "0x120": ("Brake Pressure", lambda: round(random.uniform(0, 100), 2)),
    "0x130": ("Fuel Level", lambda: round(random.uniform(0, 100), 2)),
    "0x140": ("Coolant Temperature", lambda: random.randint(70, 120)),
    "0x150": ("Battery Voltage", lambda: round(random.uniform(11.5, 14.8), 2)),
    "0x160": ("Steering Angle", lambda: round(random.uniform(-540, 540), 2)),
    "0x170": ("Airbag Status", lambda: random.choice([0, 1])),
    "0x180": ("Door Status", lambda: random.randint(0, 15)),
    "0x190": ("ABS Status", lambda: random.choice([0, 1])),
    "0x1A0": ("Transmission Gear", lambda: random.randint(0, 6)),
    "0x1B0": ("Engine Load", lambda: round(random.uniform(0, 100), 2)),
    "0x1C0": ("Oil Pressure", lambda: round(random.uniform(20, 80), 2)),
    "0x1D0": ("Odometer", lambda: random.randint(50000, 150000)),
}

# Suspicious/anomalous signals for forensic interest
ANOMALOUS_SIGNALS = {
    "0x7DF": ("OBD-II Query", lambda: "DIAGNOSTIC_REQUEST"),
    "0x7E0": ("ECU Request", lambda: "ECU_REPROGRAMMING_ATTEMPT"),
    "0x7E8": ("ECU Response", lambda: "UNAUTHORIZED_ECU_ACCESS"),
    "0x6XX": ("Unknown Signal", lambda: hex(random.randint(0, 255))),
}

def generate_can_frame(arb_id, signal_name, value):
    """Generate a realistic CAN bus data frame."""
    # Convert value to bytes representation
    if isinstance(value, int):
        data = value.to_bytes(4, byteorder='big').hex()
    elif isinstance(value, float):
        data = hex(int(value * 100)).replace("0x", "").zfill(8)
    else:
        data = value.encode().hex()[:16].zfill(8)
    return data

def simulate_normal_traffic(num_messages=100):
    """Simulate normal vehicle CAN bus traffic."""
    print(f"\n[*] Simulating {num_messages} normal CAN bus messages...")
    messages = []
    base_time = time.time() - 3600  # Simulate data from 1 hour ago

    for i in range(num_messages):
        arb_id = random.choice(list(CAN_SIGNALS.keys()))
        signal_name, value_func = CAN_SIGNALS[arb_id]
        value = value_func()
        data = generate_can_frame(arb_id, signal_name, value)
        timestamp = base_time + (i * 0.1)

        decoded = f"{signal_name}: {value}"
        save_can_message(
            timestamp=timestamp,
            arbitration_id=arb_id,
            data=data,
            channel="vcan0",
            decoded_signal=decoded
        )
        messages.append({
            "timestamp": timestamp,
            "id": arb_id,
            "signal": signal_name,
            "value": value,
            "data": data
        })

    print(f"[+] {num_messages} normal CAN messages saved to database.")
    return messages

def simulate_anomalous_traffic(num_messages=20):
    """Simulate suspicious/anomalous CAN bus activity."""
    print(f"\n[!] Simulating {num_messages} anomalous CAN bus messages...")
    messages = []
    base_time = time.time() - 1800  # 30 minutes ago

    for i in range(num_messages):
        arb_id = random.choice(list(ANOMALOUS_SIGNALS.keys()))
        signal_name, value_func = ANOMALOUS_SIGNALS[arb_id]
        value = value_func()
        data = generate_can_frame(arb_id, signal_name, value)
        timestamp = base_time + (i * 0.5)

        decoded = f"[ANOMALY] {signal_name}: {value}"
        save_can_message(
            timestamp=timestamp,
            arbitration_id=arb_id,
            data=data,
            channel="vcan0",
            decoded_signal=decoded
        )
        messages.append({
            "timestamp": timestamp,
            "id": arb_id,
            "signal": signal_name,
            "value": value,
            "data": data,
            "anomaly": True
        })

    print(f"[!] {num_messages} anomalous CAN messages saved to database.")
    return messages

def save_can_log(messages, filename="data/sample_can.log"):
    """Save CAN messages to a log file."""
    with open(filename, 'w') as f:
        f.write("# Vehicle Forensics CAN Bus Log\n")
        f.write(f"# Generated: {time.strftime('%Y-%m-%d %Human:%M:%S')}\n")
        f.write("# Format: timestamp channel arbitration_id data decoded_signal\n\n")
        for msg in messages:
            anomaly_flag = "[ANOMALY]" if msg.get("anomaly") else "[NORMAL]"
            f.write(f"{msg['timestamp']:.3f} vcan0 {msg['id']} {msg['data']} "
                   f"{anomaly_flag} {msg.get('signal', 'Unknown')}: {msg.get('value', 'N/A')}\n")
    print(f"\n[+] CAN log saved to {filename}")

if __name__ == "__main__":
    init_db()
    normal = simulate_normal_traffic(100)
    anomalous = simulate_anomalous_traffic(20)
    all_messages = normal + anomalous
    all_messages.sort(key=lambda x: x['timestamp'])
    save_can_log(all_messages)
    print("\n[✓] CAN bus simulation complete!")
    print(f"    Total messages: {len(all_messages)}")
    print(f"    Normal: {len(normal)}")
    print(f"    Anomalous: {len(anomalous)}")
