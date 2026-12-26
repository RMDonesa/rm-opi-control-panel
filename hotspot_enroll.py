"""Router side of IoT enrollment: gives a device a fixed IP and lets it skip the hotspot login.

librouteros returns a generator: a command is only sent once its reply is read. Always write
through `run()`, never a bare `api(...)`, or nothing reaches the router and no error shows.
"""

FIRST_OCTET, LAST_OCTET = 50, 149
SUBNET = "10.0.100."
ADDRESS_LIST = "IOT-Device"        # the list the firewall rules use
RATE_LIMIT = "500k/500k"
QUEUE_TYPE = "CAKE-RM_DL"


class EnrollError(Exception):
    """Shown to the user as is."""


def norm_mac(value) -> str:
    return str(value or "").strip().upper()


def run(api, cmd, **params) -> tuple:
    """Send a command and read the whole reply; router errors are raised here."""
    return tuple(api(cmd, **params))


def used_ips(api, mac: str) -> set:
    """Addresses reserved by, or in use by, any other device."""
    used = set()
    for lease in run(api, '/ip/dhcp-server/lease/print'):
        if norm_mac(lease.get('mac-address')) != mac:
            used.update(str(lease.get(k)) for k in ('address', 'active-address') if lease.get(k))
    for arp in run(api, '/ip/arp/print'):
        if arp.get('complete') and norm_mac(arp.get('mac-address')) != mac:
            used.add(str(arp.get('address')))
    return used


def pick_ip(used: set, current: str = "") -> str:
    """Keep the device's own address if it is already in the range, else the first free one."""
    pool = [f"{SUBNET}{n}" for n in range(FIRST_OCTET, LAST_OCTET + 1)]
    if current in pool and current not in used:
        return current
    for ip in pool:
        if ip not in used:
            return ip
    raise EnrollError(f"No free IPs left in {pool[0]} - {pool[-1]}.")


def _leases_of(api, mac: str) -> list:
    return [l for l in run(api, '/ip/dhcp-server/lease/print') if norm_mac(l.get('mac-address')) == mac]


def _save_lease(api, mac: str, ip: str, comment: str):
    fields = {'address': ip, 'address-lists': ADDRESS_LIST, 'rate-limit': RATE_LIMIT,
              'queue-type': QUEUE_TYPE, 'comment': comment}
    leases = _leases_of(api, mac)
    if not leases:
        run(api, '/ip/dhcp-server/lease/add', **{'mac-address': mac, 'server': 'all', **fields})
        return
    # Edit the lease in place: if a step fails, the device still has its old one.
    lease = next((l for l in leases if not l.get('dynamic')), leases[0])
    if lease.get('dynamic'):
        run(api, '/ip/dhcp-server/lease/make-static', **{'.id': lease['.id']})
        lease = next((l for l in _leases_of(api, mac) if not l.get('dynamic')), None)
        if not lease:
            raise EnrollError("The router did not make the lease static.")
    run(api, '/ip/dhcp-server/lease/set', **{'.id': lease['.id'], **fields})


def _save_binding(api, mac: str, ip: str, comment: str):
    found = [b for b in run(api, '/ip/hotspot/ip-binding/print') if norm_mac(b.get('mac-address')) == mac]
    if not found:
        # By MAC only, so it already works while the device is still on its old IP.
        run(api, '/ip/hotspot/ip-binding/add', **{'mac-address': mac, 'type': 'bypassed', 'comment': comment})
        return
    fields = {'.id': found[0]['.id'], 'type': 'bypassed', 'disabled': 'no', 'comment': comment}
    for key in ('address', 'to-address'):  # else it keeps pointing at the device's old IP
        if found[0].get(key):
            fields[key] = ip
    run(api, '/ip/hotspot/ip-binding/set', **fields)


def bound_macs(bindings, leases) -> set:
    """MACs that already have a hotspot entry, so the scan can hide them.

    An entry with an IP and a MAC only works on that IP. If the device now has another IP it is
    left out here, so it shows up again and can be enrolled again.
    """
    ips = {}
    for lease in leases:
        found = ips.setdefault(norm_mac(lease.get('mac-address')), set())
        found.update(str(lease.get(k)) for k in ('address', 'active-address') if lease.get(k))
    macs = set()
    for b in bindings:
        mac, address = norm_mac(b.get('mac-address')), str(b.get('address') or "")
        if mac and (not address or not ips.get(mac) or address in ips[mac]):
            macs.add(mac)
    return macs


def enroll_device(api, mac: str, name: str) -> dict:
    """Enroll one device, then read the lease back. Raises if the router did not keep it."""
    mac = norm_mac(mac)
    name = str(name or "IoT Device").strip()
    comment = name if name.upper().startswith("IOT") else f"IOT - {name}"
    before = _leases_of(api, mac)
    static = next((l for l in before if not l.get('dynamic')), before[0] if before else {})
    ip = pick_ip(used_ips(api, mac), str(static.get('address') or ""))

    _save_lease(api, mac, ip, comment)
    _save_binding(api, mac, ip, comment)

    after = next((l for l in _leases_of(api, mac) if str(l.get('address')) == ip and not l.get('dynamic')), None)
    if not after:
        raise EnrollError(f"The router did not save {ip} for {mac}.")
    active = str(after.get('active-address') or "")
    return {"mac": mac, "ip": ip, "device_name": name, "restart_needed": active != ip}
