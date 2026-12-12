"""Read-only local client for the GoodWe GW8000-ES-C10 (ESC platform).

The dongle speaks Modbus RTU inside DTLS on UDP 8899. Only function 3 (read holding
registers) is implemented, so this module cannot change any inverter setting.
Registers follow github.com/marcelblijleven/goodwe (PR 136 DTLS, PR 138 ESC capture).
"""
import select
import socket
import struct
import time

SLAVE, READ = 0xF7, 0x03
RUNNING_BASE, RUNNING_COUNT = 35100, 125
BATTERY_BASE, BATTERY_COUNT = 37000, 24
FAULTS = {
    0: "GFCI Device Check Failure", 1: "AC HCT Check Failure", 3: "DCI Consistency Failure",
    4: "GFCI Consistency Failure", 6: "GFCI Device Failure", 7: "Relay Device Failure",
    8: "AC HCT Failure", 9: "Utility Loss", 10: "Ground I Failure", 11: "DC Bus High",
    12: "Internal Fan Failure", 13: "Over Temperature", 14: "Utility Phase Failure",
    15: "PV Over Voltage", 16: "External Fan Failure", 17: "Vac Failure", 18: "Isolation Failure",
    19: "DC Injection High", 20: "Back-Up Over Load", 22: "Fac Consistency Failure",
    23: "Vac Consistency Failure", 25: "Relay Check Failure", 27: "Phase Angle Failure",
    28: "DSP communication failure", 29: "Fac Failure", 30: "EEPROM R/W Failure",
    31: "Internal Communication Failure",
}
MODES = {0: "Waiting", 1: "Normal", 2: "Off-grid", 3: "Fault", 4: "Updating", 5: "Self-check"}


class GoodweError(Exception):
    """No usable answer from the inverter."""


def crc16(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return struct.pack("<H", crc)


def build_request(register, count):
    body = struct.pack(">BBHH", SLAVE, READ, register, count)
    return body + crc16(body)


def payload(frame, count):
    """Check an AA55-prefixed Modbus answer and return its register bytes."""
    size = count * 2
    if len(frame) < size + 7 or frame[:4] != bytes((0xAA, 0x55, SLAVE, READ)) or frame[4] != size:
        raise GoodweError(f"unexpected answer ({len(frame)} bytes)")
    if crc16(frame[2:5 + size]) != frame[5 + size:7 + size]:
        raise GoodweError("bad checksum")
    return frame[5:5 + size]


def battery_watts(raw, mode):
    """Dashboard convention: charging is positive, discharging negative."""
    return abs(raw) if mode == 3 else -abs(raw) if mode == 2 else 0


def status_text(mode, errors):
    names = [FAULTS.get(b, f"Fault bit {b}") for b in range(32) if errors >> b & 1]
    return ", ".join(names) if names else MODES.get(mode, f"Mode {mode}")


def parse(running, battery=None):
    def reg(addr, fmt=">H", data=running, base=RUNNING_BASE):
        return struct.unpack_from(fmt, data, (addr - base) * 2)[0]

    inverter_w, export_w = reg(35138, ">h"), reg(35140, ">h")
    # ESC quirk: MPPT1 has two string inputs (PV1, PV2); MPPT2 volts/amps are in the PV3
    # registers but its power is in the one labelled PV2.
    out = {
        "m1_v": reg(35103) / 10, "s1_a": reg(35104) / 10, "s2_a": reg(35108) / 10,
        "m1_w": reg(35105, ">I"), "m2_v": reg(35111) / 10, "m2_a": reg(35112) / 10,
        "m2_w": reg(35109, ">I"),
        "vac": reg(35121) / 10, "iac": reg(35122) / 10, "freq": reg(35123) / 100,
        "grid_w": -export_w, "load_w": max(0, inverter_w - export_w),
        "backup_w": max(0, reg(35170, ">h")), "inv_temp": reg(35174, ">h") / 10,
        "batt_v": reg(35180) / 10, "batt_a": abs(reg(35181, ">h")) / 10,
        "batt_w": battery_watts(reg(35182, ">i"), reg(35184)),
        "mode": reg(35187), "errors": reg(35189, ">I"),
        "e_total": reg(35191, ">I") / 10, "e_day": reg(35193, ">I") / 10,
        "e_load_day": reg(35205) / 10,
    }
    out["m1_a"] = round(out["s1_a"] + out["s2_a"], 1)
    out["pv_w"] = out["m1_w"] + out["m2_w"]
    out["status"] = status_text(out["mode"], out["errors"])
    if not (0 <= out["pv_w"] < 20000 and out["vac"] < 400):
        raise GoodweError("readings out of range")
    if battery:
        def bat(addr):
            return reg(addr, ">H", battery, BATTERY_BASE)
        out.update(bms_temp=bat(37003) / 10, charge_limit=bat(37004), discharge_limit=bat(37005),
                   soc=bat(37007), soh=bat(37008),
                   # Low words only: the high warning word reads 7 on a healthy CFE battery.
                   bms_errors=bat(37006), bms_warnings=bat(37010))
        if out["soc"] > 100:
            raise GoodweError("battery SOC out of range")
    return out


def discover(timeout=3):
    """Find the dongle's IP on this /24, or None. Each address is asked directly, because the
    usual broadcast does not get from the Pi's cable to the dongle's Wi-Fi."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("192.0.2.1", 9))      # sends nothing; only reveals this machine's LAN address
        subnet = sock.getsockname()[0].rsplit(".", 1)[0]
    except OSError:
        return None
    finally:
        sock.close()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        for host in range(1, 255):
            try:
                sock.sendto(b"WIFIKIT-214028-READ", (f"{subnet}.{host}", 48899))
            except OSError:
                pass
            time.sleep(0.005)
        deadline = time.monotonic() + timeout
        while (left := deadline - time.monotonic()) > 0:
            sock.settimeout(left)
            try:
                data, addr = sock.recvfrom(1024)
            except ConnectionError:
                continue
            if data.startswith(b"dongle"):
                return addr[0]
    except OSError:
        pass
    finally:
        sock.close()
    return None


class GoodweLocal:
    """One reusable DTLS session. The dongle accepts a single client at a time."""

    def __init__(self, host, port=8899, timeout=4):
        self.host, self.port, self.timeout = host, port, timeout
        self._sock = self._conn = None

    def read(self):
        try:
            running = self._read_block(RUNNING_BASE, RUNNING_COUNT)
            battery = self._read_block(BATTERY_BASE, BATTERY_COUNT)
        except Exception as exc:
            self.close()
            raise exc if isinstance(exc, GoodweError) else GoodweError(repr(exc)) from exc
        return parse(running, battery)

    def close(self):
        conn, sock, self._conn, self._sock = self._conn, self._sock, None, None
        try:
            if conn:
                conn.shutdown()
                self._flush(conn, sock)
        except Exception:
            pass
        if sock:
            sock.close()

    def _read_block(self, base, count):
        if self._conn is None:
            self._connect()
        self._conn.send(build_request(base, count))
        return payload(self._run(lambda: self._conn.recv(4096), self.timeout), count)

    def _connect(self):
        from OpenSSL import SSL  # only needed on the Pi
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sock.connect((self.host, self.port))
        ctx = SSL.Context(SSL.DTLS_METHOD)
        ctx.set_verify(SSL.VERIFY_NONE, lambda *_: True)  # the dongle has a placeholder certificate
        ctx.set_cipher_list(b"DEFAULT:@SECLEVEL=0")
        # DTLS 1.2 only: newer OpenSSL opens with post-quantum keys, too big for the dongle's buffer.
        ctx.set_max_proto_version(0xFEFD)
        self._conn = SSL.Connection(ctx, None)
        self._conn.set_connect_state()
        self._run(self._conn.do_handshake, self.timeout * 3)

    def _run(self, action, timeout):
        """Drive the memory-BIO connection over UDP until `action` completes."""
        from OpenSSL import SSL
        deadline = time.monotonic() + timeout
        while True:
            try:
                result = action()
                self._flush(self._conn, self._sock)
                return result
            except SSL.WantReadError:
                self._flush(self._conn, self._sock)
            left = deadline - time.monotonic()
            if left <= 0:
                raise GoodweError("inverter did not answer (another app may be connected)")
            if select.select([self._sock], [], [], min(left, 0.5))[0]:
                self._conn.bio_write(self._sock.recv(4096))

    @staticmethod
    def _flush(conn, sock):
        from OpenSSL import SSL
        while True:
            try:
                sock.send(conn.bio_read(4096))
            except SSL.WantReadError:
                return
