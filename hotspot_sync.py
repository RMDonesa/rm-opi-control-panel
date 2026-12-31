#!/usr/bin/env python3
import os
import sys
import json
import logging
import argparse
import requests
import paramiko
from librouteros import connect

# ---------------------------------------------------------
# HOME CONFIGURATION
# ---------------------------------------------------------
MT_HOST = "10.0.100.1"
MT_USER = os.environ.get("MT_USER")
MT_PASS = os.environ.get("MT_PASS")
MT_SSH_KEY = os.environ.get("MT_SSH_KEY", "/root/.ssh/hapax2_ed25519")  # router key login; password stays as fallback

# Map router profiles to their canonical consolidated profile
PROFILE_MAP = {
    "home_bypassed": "home_bypassed",
    "home_bypassed_non_heavy": "home_bypassed",
    "_guest_bypass2": "_guest_bypass2",
    "RM_Profile": "RM_Profile",
    "RM_Profile_heavy": "RM_Profile",
    "RM_Profile_PC": "RM_Profile_PC",
    "RM_Profile_PC_non_heavy": "RM_Profile_PC"
}

# All profiles fetched on this MikroTik
SYNC_PROFILES = list(PROFILE_MAP.keys())

# Canonical target profiles used for consolidation and provisioning
CONSOLIDATED_PROFILES = ["home_bypassed", "_guest_bypass2", "RM_Profile", "RM_Profile_PC"]

# Tailscale Peer Endpoint (Redtop OPi)
PEER_IP = "10.0.0.40"
PEER_PORT = 5000
PEER_TIMEOUT = 20

# Relocated Paths
BASE_DIR = "/home/orangepi/flask"
LOCAL_DIR = os.path.join(BASE_DIR, "mikrotik/mikrotik_data/local")
CONSOLIDATED_DIR = os.path.join(BASE_DIR, "mikrotik/mikrotik_data/consolidated")
LOCAL_FILE = os.path.join(LOCAL_DIR, "local_users.json")
CONSOLIDATED_FILE = os.path.join(CONSOLIDATED_DIR, "consolidated_users.json")
DIRTY_FLAG_FILE = os.path.join(CONSOLIDATED_DIR, "sync_dirty.flag")
LOG_FILE = os.path.join(BASE_DIR, "logs/hotspot_sync.log")

os.makedirs(LOCAL_DIR, exist_ok=True)
os.makedirs(CONSOLIDATED_DIR, exist_ok=True)
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("HotspotSync")


def run_ssh_commands(commands):
    """Executes RouterOS CLI commands individually via Paramiko SSH."""
    if not commands:
        return True
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(MT_HOST, username=MT_USER, password=MT_PASS, timeout=10, key_filename=(MT_SSH_KEY if os.path.exists(MT_SSH_KEY) else None))
        
        success_count = 0
        for cmd in commands:
            cmd = cmd.strip()
            if not cmd:
                continue
            
            _, stdout, stderr = client.exec_command(cmd)
            err = stderr.read().decode().strip()
            
            if err:
                logger.error(f"[SSH Error on '{cmd}']: {err}")
            else:
                success_count += 1

        client.close()
        logger.info(f"Processed {success_count}/{len(commands)} commands successfully via SSH.")
        return True
    except Exception as e:
        logger.error(f"[SSH Connection Error] {e}")
        return False


def save_json(path, data):
    """All or nothing, so a power cut never leaves half a file."""
    new = path + ".new"
    with open(new, 'w') as f:
        json.dump(data, f, indent=4)
        f.flush()
        os.fsync(f.fileno())
    os.replace(new, path)


def normalize_mac(val):
    return str(val).strip().upper() if val else ""


def get_user_identity(user_obj):
    mac = normalize_mac(user_obj.get("mac_address") or user_obj.get("mac-address"))
    if mac:
        return mac
    return str(user_obj.get("name", "")).strip().upper()


def merge_user_records(existing, incoming):
    if not existing:
        return incoming

    ex_comment = str(existing.get("comment", "")).strip().upper()
    in_comment = str(incoming.get("comment", "")).strip().upper()

    if ex_comment == "DELETE" or in_comment == "DELETE":
        existing["comment"] = "DELETE"
        return existing

    if not ex_comment and in_comment:
        return incoming
    return existing


def get_api():
    return connect(username=MT_USER, password=MT_PASS, host=MT_HOST)


# ---------------------------------------------------------
# STAGE 1: FETCH LOCAL USERS & NORMALIZE PROFILES
# ---------------------------------------------------------
def stage_fetch():
    logger.info(f"[STAGE 1: FETCH] Scanning {MT_HOST} for profiles {SYNC_PROFILES}...")
    try:
        api = get_api()
        all_users = list(api('/ip/hotspot/user/print'))

        seen_keys = {}
        filtered_users = []

        for u in all_users:
            raw_prof = u.get('profile')
            if raw_prof in PROFILE_MAP:
                canonical_prof = PROFILE_MAP[raw_prof]
                key = (get_user_identity(u), canonical_prof)
                seen_keys.setdefault(key, []).append(u)

        # De-duplicate entries on MikroTik using SSH
        delete_commands = []
        for key, records in seen_keys.items():
            if len(records) > 1:
                logger.warning(f"Found {len(records)} duplicates for: {key}")
                records.sort(key=lambda r: 1 if str(r.get('comment', '')).strip() else 0, reverse=True)
                winner = records[0]

                for loser in records[1:]:
                    loser_name = str(loser.get('name', '')).strip()
                    if loser_name:
                        delete_commands.append(f'/ip hotspot user remove [find name="{loser_name}"]')
            else:
                winner = records[0]

            canonical_prof = PROFILE_MAP[winner.get("profile")]
            filtered_users.append({
                "comment": str(winner.get("comment", "")).strip(),
                "server": winner.get("server", "all"),
                "name": str(winner.get("name", "")).strip(),
                "mac_address": normalize_mac(winner.get("mac-address", "")),
                "profile": canonical_prof
            })

        if delete_commands:
            run_ssh_commands(delete_commands)

        with open(LOCAL_FILE, 'w') as f:
            json.dump(filtered_users, f, indent=4)

        logger.info(f"[STAGE 1: FETCH] Cached {len(filtered_users)} local users normalized to {LOCAL_FILE}")

    except Exception as e:
        logger.error(f"[STAGE 1: FETCH] Fetch failure: {e}")


# ---------------------------------------------------------
# STAGE 2: CONSOLIDATE (READ PEER OVER TAILSCALE)
# ---------------------------------------------------------
def stage_consolidate():
    logger.info(f"[STAGE 2: CONSOLIDATE] Fetching peer list from http://{PEER_IP}:{PEER_PORT}...")

    local_users = []
    if os.path.exists(LOCAL_FILE):
        try:
            with open(LOCAL_FILE, 'r') as f:
                local_users = json.load(f)
        except Exception as e:
            logger.error(f"Error reading local file: {e}")

    peer_users = []
    try:
        url = f"http://{PEER_IP}:{PEER_PORT}/api/sync/local_users"
        res = requests.get(url, timeout=PEER_TIMEOUT,
                           headers={"X-Device-Token": os.environ.get("DEVICE_TOKEN_SYNC", "")})
        if res.status_code == 200:
            peer_users = res.json()
            logger.info(f"Retrieved {len(peer_users)} users from peer ({PEER_IP}).")
        else:
            logger.warning(f"Peer returned HTTP {res.status_code}.")
    except Exception as e:
        logger.warning(f"Peer unreachable: {e}. Consolidating local and prior cache.")

    existing_consolidated = []
    if os.path.exists(CONSOLIDATED_FILE):
        try:
            with open(CONSOLIDATED_FILE, 'r') as f:
                existing_consolidated = json.load(f)
        except Exception:
            existing_consolidated = []

    merged = {}
    for dataset in [existing_consolidated, local_users, peer_users]:
        for u in dataset:
            canonical_prof = PROFILE_MAP.get(u.get("profile"), u.get("profile"))
            if canonical_prof not in CONSOLIDATED_PROFILES:
                continue
            u["profile"] = canonical_prof
            key = (get_user_identity(u), canonical_prof)
            if not key[0]:
                continue
            if key not in merged:
                merged[key] = u
            else:
                merged[key] = merge_user_records(merged[key], u)

    consolidated_list = list(merged.values())

    save_json(CONSOLIDATED_FILE, consolidated_list)

    with open(DIRTY_FLAG_FILE, 'w') as f:
        f.write("dirty\n")

    logger.info(f"[STAGE 2: CONSOLIDATE] Consolidated database updated ({len(consolidated_list)} entries).")


def deletes_not_done(pending):
    """Reads the router again. All marks stay when it cannot be read."""
    if not pending:
        return []
    try:
        live = {(get_user_identity(u), PROFILE_MAP.get(u.get("profile")))
                for u in get_api()('/ip/hotspot/user/print')}
    except Exception as e:
        logger.error(f"Cannot check the deleted users: {e}")
        return list(pending.values())
    return [mark for key, mark in pending.items() if key in live]


# ---------------------------------------------------------
# STAGE 3: PROVISION TO MIKROTIK USING PARAMIKO SSH
# ---------------------------------------------------------
def stage_provision():
    logger.info("[STAGE 3: PROVISION] Comparing local MikroTik state against consolidated database...")

    if not os.path.exists(CONSOLIDATED_FILE):
        logger.warning("Consolidated database missing. Run --consolidate first.")
        return

    with open(CONSOLIDATED_FILE, 'r') as f:
        consolidated_users = json.load(f)

    try:
        api = get_api()
        live_users = list(api('/ip/hotspot/user/print'))
    except Exception as e:
        logger.error(f"Cannot read live MikroTik state: {e}")
        return

    # Map existing live users using their canonical equivalents
    live_map = {}
    for u in live_users:
        raw_prof = u.get('profile')
        if raw_prof in PROFILE_MAP:
            canonical_prof = PROFILE_MAP[raw_prof]
            k = (get_user_identity(u), canonical_prof)
            live_map[k] = u

    ssh_commands = []
    remaining_consolidated = []
    pending_deletes = {}  # delete marks whose user is still on the router

    # 1. Process DELETE Tombstones
    for c in consolidated_users:
        ident = get_user_identity(c)
        canonical_prof = c.get("profile")
        k = (ident, canonical_prof)
        comment_val = str(c.get("comment", "")).strip().upper()

        if comment_val == "DELETE":
            if k in live_map:
                name_val = str(live_map[k].get('name', '')).strip()
                ssh_commands.append(f'/ip hotspot user remove [find name="{name_val}"]')
                pending_deletes[k] = c
                logger.info(f"[TOMBSTONE QUEUED] Delete '{name_val}' ({ident})")
            continue
        remaining_consolidated.append(c)

    # 2. Build ADD and SET Commands
    added_count = 0
    updated_count = 0

    for c in remaining_consolidated:
        ident = get_user_identity(c)
        canonical_prof = c.get("profile")
        k = (ident, canonical_prof)

        name = str(c.get("name", "")).strip() or ident
        comment = str(c.get("comment", "")).strip()
        server = c.get("server", "all") or "all"
        mac = normalize_mac(c.get("mac_address", ""))

        clean_comment = comment.replace('"', '\\"')

        if k in live_map:
            local_rec = live_map[k]
            if not str(local_rec.get("comment", "")).strip() and comment:
                ssh_commands.append(f'/ip hotspot user set [find name="{name}"] comment="{clean_comment}"')
                updated_count += 1
        else:
            # Provision as the canonical base profile
            cmd = f'/ip hotspot user add name="{name}" server="{server}" profile="{canonical_prof}"'
            if clean_comment:
                cmd += f' comment="{clean_comment}"'
            if mac:
                cmd += f' mac-address="{mac}"'
            ssh_commands.append(cmd)
            added_count += 1

    # 3. Execute all commands individually via SSH
    if ssh_commands:
        logger.info(f"Executing {len(ssh_commands)} commands via SSH...")
        success = run_ssh_commands(ssh_commands)
        if success:
            logger.info(f"[STAGE 3: PROVISION] Finished via SSH. Added: {added_count}, Updated: {updated_count}.")
        else:
            logger.error("[STAGE 3: PROVISION] Error executing SSH commands.")
    else:
        logger.info("[STAGE 3: PROVISION] Router is already in sync. Zero commands needed.")

    # 4. Drop a delete mark only once the user is really gone from the router
    kept = deletes_not_done(pending_deletes)
    save_json(CONSOLIDATED_FILE, remaining_consolidated + kept)
    if kept:
        logger.warning(f"[TOMBSTONE KEPT] {len(kept)} user(s) still on the router. The next sync tries again.")

    if not kept and os.path.exists(DIRTY_FLAG_FILE):
        os.remove(DIRTY_FLAG_FILE)

    stage_fetch()


# ---------------------------------------------------------
# CLI ARGUMENT DISPATCHER
# ---------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MikroTik Hotspot Sync (Paramiko SSH - Home)")
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--consolidate", action="store_true")
    parser.add_argument("--provision", action="store_true")

    args = parser.parse_args()

    if args.fetch:
        stage_fetch()
    elif args.consolidate:
        stage_consolidate()
    elif args.provision:
        stage_provision()
    else:
        parser.print_help()