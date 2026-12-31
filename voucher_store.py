"""The list of unsold Redtop voucher codes (mikrotik/Vouchers.json): {price: [code, ...]}.

A file that cannot be read is never saved over, one change runs at a time, and a save is all or nothing.
"""
import json
import os
import threading


class VouchersUnreadable(Exception):
    """The file is there, but it is damaged or cannot be opened."""


class VoucherStore:
    def __init__(self, path):
        self.path = path
        self._lock = threading.Lock()

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return {}
        except (OSError, ValueError) as e:
            raise VouchersUnreadable(str(e)) from e
        if not isinstance(data, dict) or not all(isinstance(codes, list) for codes in data.values()):
            raise VouchersUnreadable("not a list of codes per price")
        return data

    def _save(self, data):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        new = self.path + ".new"
        with open(new, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(self.path):
            os.chmod(new, os.stat(self.path).st_mode & 0o777)
        os.replace(new, self.path)

    def add(self, price, codes):
        with self._lock:
            data = self.load()
            known = data.setdefault(price, [])
            known.extend(c for c in dict.fromkeys(codes) if c and c not in known)
            self._save(data)

    def take(self, code):
        """Removes a used code. Returns its price, or None when the code is not in the list."""
        with self._lock:
            data = self.load()
            for price, codes in data.items():
                if code in codes:
                    codes.remove(code)
                    self._save(data)
                    return price
        return None
