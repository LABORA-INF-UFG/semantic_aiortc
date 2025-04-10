import subprocess

def set_bandwidth_limit(interface: str, rate: str) -> None:
    try:
        # Clear existing rules
        subprocess.run(["sudo", "tc", "qdisc", "del", "dev", interface, "root"], check=False)
        
        # Add new rule
        subprocess.run(
            ["sudo", "tc", "qdisc", "add", "dev", interface, "root", "tbf", "rate", rate, "burst", "32kbit", "latency", "400ms"],
            check=True
        )
        print(f"Bandwidth limit set to {rate} on interface {interface}")
    except subprocess.CalledProcessError as e:
        print(f"Failed to set bandwidth limit: {e}")

def set_network_delay(interface: str, delay: str) -> None:
    try:
        # Clear existing rules
        subprocess.run(["sudo", "tc", "qdisc", "del", "dev", interface, "root"], check=False)
        
        # Add new rule
        subprocess.run(
            ["sudo", "tc", "qdisc", "add", "dev", interface, "root", "netem", "delay", delay],
            check=True
        )
        print(f"Network delay of {delay} added on interface {interface}")
    except subprocess.CalledProcessError as e:
        print(f"Failed to set network delay: {e}")

def clear_traffic_control(interface: str) -> None:
    try:
        subprocess.run(["sudo", "tc", "qdisc", "del", "dev", interface, "root"], check=True)
        print(f"Traffic control rules cleared on interface {interface}")
    except subprocess.CalledProcessError as e:
        print(f"Failed to clear traffic control rules: {e}")