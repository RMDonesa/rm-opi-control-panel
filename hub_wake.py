"""Wake the Nest Hub so Spotify lists it as a Connect device.

Stub on purpose. The only known way (spotcast's method: an sp_dc cookie turned into a
web-player token through a reverse-engineered TOTP secret, then the Cast app CC32E753
with namespace urn:x-cast:com.spotify.chromecast.secure.v1, getInfo/addUser) breaks
whenever Spotify rotates the secret, and spotcast itself is abandoned (2026).
Until the user decides to maintain that, waking is "not available" and play() shows
the "say 'Hey Google, play Spotify' once" message.
"""


class WakeError(Exception):
    pass


def wake_hub(hub_ip, sp_dc, timeout=15):
    """Return the Spotify Connect device id after waking the Hub, or raise WakeError."""
    raise WakeError("Automatic Hub wake-up is not set up")
