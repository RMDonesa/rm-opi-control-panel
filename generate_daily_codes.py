#!/usr/bin/env python3
import os
import sys
import json
import random
import logging
import requests
import paramiko
from datetime import datetime

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------
HOME_MT_HOST = "10.0.100.1"
HOME_MT_USER = os.environ.get("MT_USER")
HOME_MT_PASS = os.environ.get("MT_PASS")
MT_SSH_KEY = os.environ.get("MT_SSH_KEY", "/root/.ssh/hapax2_ed25519")  # router key login; password stays as fallback

REDTOP_OPI_URL = "http://10.0.0.40:5000/api/receive_daily_codes"
# Change lines 19-20 to:
BASE_DIR = "/home/orangepi/flask"
DAILY_CODES_FILE = os.path.join(BASE_DIR, "mikrotik/daily_wifi_codes.json")
LOG_FILE = os.path.join(BASE_DIR, "logs/daily_codes.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("DailyCodeGenerator")

def generate_code(prefix):
    return f"{prefix}{random.randint(0, 9999):04d}"

def update_home_mikrotik_via_ssh(guest_code, helper_code):
    logger.info(f"Connecting to Home MikroTik via SSH ({HOME_MT_HOST})...")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(HOME_MT_HOST, username=HOME_MT_USER, password=HOME_MT_PASS, timeout=10, key_filename=(MT_SSH_KEY if os.path.exists(MT_SSH_KEY) else None))
        
        # Safe foreach loop: deletes any existing accounts with temp comments first
        ros_script = (
            ':foreach i in=[/ip hotspot user find comment="temp_guest"] do={ /ip hotspot user remove $i; }; '
            ':foreach i in=[/ip hotspot user find comment="temp_helper"] do={ /ip hotspot user remove $i; }; '
            f'/ip hotspot user add name="{guest_code}" server=all profile="guest_bypass_auth" comment="temp_guest"; '
            f'/ip hotspot user add name="{helper_code}" server=all profile="_guest_bypass2_AUTH" comment="temp_helper";'
        )
        
        _, stdout, stderr = client.exec_command(ros_script)
        err = stderr.read().decode().strip()
        client.close()
        
        if err:
            logger.error(f"Home RouterOS error: {err}")
        else:
            logger.info(f"Home MikroTik provisioned: Guest='{guest_code}', Helper='{helper_code}'")
            
    except Exception as e:
        logger.error(f"Home MikroTik SSH connection failed: {e}")
def push_to_redtop(generated):
    logger.info(f"Pushing codes to Redtop OPi ({REDTOP_OPI_URL})...")
    try:
        res = requests.post(REDTOP_OPI_URL, json=generated, timeout=15,
                            headers={"X-Device-Token": os.environ.get("DEVICE_TOKEN_SYNC", "")})
        if res.status_code == 200:
            logger.info("Successfully delivered codes to Redtop OPi.")
        else:
            logger.warning(f"Redtop OPi returned HTTP {res.status_code}: {res.text}")
    except Exception as e:
        logger.error(f"Could not reach Redtop OPi over Tailscale: {e}")

def main():
    logger.info("=== Starting Daily Wi-Fi Code Generation Cycle ===")
    
    guest_code = generate_code("TMP")
    helper_code = generate_code("HLP")
    
    generated = {
        "guest": guest_code,
        "helper": helper_code,
        "updated": datetime.now().strftime("%Y-%m-%d %I:%M %p")
    }
    logger.info(f"Generated: Guest='{guest_code}', Helper='{helper_code}'")

    # 1. Save locally for Home dashboard
    with open(DAILY_CODES_FILE, 'w') as f:
        json.dump(generated, f, indent=4)

    # 2. Provision directly to Home MikroTik via SSH
    update_home_mikrotik_via_ssh(guest_code, helper_code)

    # 3. Push to Redtop OPi over Tailscale
    push_to_redtop(generated)

    logger.info("=== Finished Daily Code Cycle ===")

if __name__ == "__main__":
    main()