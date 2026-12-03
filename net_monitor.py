import threading
import time
import requests
import json
import subprocess
import os

# Path for the ping status JSON file
PING_STATUS_FILE = 'ping_status.json'
CONFIG_FILE = 'net_monitor_config.json'

def save_ping_status(failed_ping_count, ping_attempts):
    """Save the ping status (failed/total pings) to the JSON file."""
    with open(PING_STATUS_FILE, 'w') as f:
        json.dump({"failed": failed_ping_count, "total": ping_attempts}, f)

def load_net_monitor_config():
    """Load the net monitor configuration from the config file."""
    if not os.path.exists(CONFIG_FILE):
        # Return default config if the file does not exist
        return {
            "enabled": False,
            "ping_interval": 10,  # Default ping interval (in seconds)
            "ping_attempts": 5,   # Default number of ping attempts
            "failure_threshold": 20,  # Default failure threshold (percentage)
            "ping_url": "https://clients3.google.com/generate_204",  # Default URL for pinging
            "active_pins": [],  # Default relay pins (none selected)
        }

    with open(CONFIG_FILE, 'r') as f:
        return json.load(f)

def save_net_monitor_config(config):
    """Save the net monitor configuration to the config file."""
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)


import subprocess

def is_connected(url="8.8.8.8"):
    try:
        result = subprocess.run(
            ["ping", "-c", "1", url],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        print(f"Output: {result.stdout.decode('utf-8')}")
        print(f"Error: {result.stderr.decode('utf-8')}")
        
        if result.returncode == 0:
            print(f"Ping successful to {url}")
            return True
        else:
            print(f"Ping failed to {url}")
            return False
    except Exception as e:
        print(f"Error: {str(e)}")
        return False



def monitor_internet(relay_pins, wiringpi):
    """Monitor the internet connection and activate relays if necessary."""
    while True:
        # Load net monitor configuration
        config = load_net_monitor_config()

        # Ensure monitoring is enabled
        if not config.get("enabled"):
            time.sleep(5)  # Wait before retrying
            continue

        interval = config.get("ping_interval", 10)  # Ping interval (in seconds)
        ping_attempts = config.get("ping_attempts", 5)  # Number of ping attempts
        ping_url = config.get("ping_url", "https://clients3.google.com/generate_204")  # Default URL

        # Track failed pings
        failed_ping_count = 0

        # Loop through the number of ping attempts
        for _ in range(ping_attempts):
            if not is_connected(url=ping_url):
                failed_ping_count += 1
            time.sleep(interval / ping_attempts)  # Distribute pings evenly over the interval

        # Save the ping status (failed/total) to the JSON file
        save_ping_status(failed_ping_count, ping_attempts)

        # Check relay pins if necessary (you can adjust this logic as needed)
        failure_threshold = config.get("failure_threshold", 20)  # Failure threshold (percentage)
        if failed_ping_count >= (failure_threshold / 100) * ping_attempts:
            print(f"[NetMonitor] No internet. {failed_ping_count}/{ping_attempts} pings failed.")
            for pin_id in config.get("active_pins", []):
                if pin_id in relay_pins:
                    wiringpi.digitalWrite(relay_pins[pin_id], wiringpi.LOW)  # Turn relay ON
                    print(f"[Relay] Turned ON relay {pin_id} due to no internet.")

        time.sleep(5)  # Wait for the next interval before checking again

def start_net_monitor(relay_pins, wiringpi):
    """Start the internet monitor in a separate thread."""
    thread = threading.Thread(target=monitor_internet, args=(relay_pins, wiringpi), daemon=True)
    thread.start()
