"""Talks to the YouTube app on the Nest Hub (pychromecast + casttube).

Unofficial: it may break without notice when YouTube changes this."""
import logging
import time

import requests

from youtube_end import YOUTUBE_APP

log = logging.getLogger(__name__)


class CastError(Exception):
    pass


def _lounge(screen_id):
    from casttube import YouTubeSession

    class Lounge(YouTubeSession):
        def _do_post(self, url, data=None, params=None, headers=None, session_request=False):
            # casttube's own version has no timeout and could hang the Play button.
            r = requests.post(url, data=data, params=params, timeout=10, headers={
                "Origin": "https://www.youtube.com/",
                "Content-Type": "application/x-www-form-urlencoded", **(headers or {})})
            r.raise_for_status()
            if session_request:
                self._req_count += 1
            self._rid += 1
            return r

        def autoplay_off(self):
            self._bind()
            self._do_post("https://www.youtube.com/api/lounge/bc/bind", session_request=True,
                          headers={"X-YouTube-LoungeId-Token": self._lounge_token},
                          params={"SID": self._sid, "gsessionid": self._gsession_id,
                                  "RID": self._rid, "VER": 8, "CVER": 1},
                          data={"count": 1, "req0__sc": "setAutoplayMode",
                                "req0_autoplayMode": "DISABLED"})

    return Lounge(screen_id)


class HubCast:
    """One open connection to the Hub."""

    def __init__(self, hub_ip, timeout=10):
        import pychromecast
        self.cast = None
        try:
            info = pychromecast.dial.get_device_info(hub_ip, timeout=timeout)
            if info:
                self.cast = pychromecast.get_chromecast_from_host(
                    (hub_ip, 8009, info.uuid, info.model_name, info.friendly_name),
                    timeout=timeout)
                self.cast.wait(timeout=timeout)
        except Exception as e:
            self.close()
            raise CastError(f"Could not reach the Hub at {hub_ip} ({type(e).__name__}).")
        if not self.cast or not self.cast.status:
            self.close()
            raise CastError(f"The Hub did not answer at {hub_ip}.")

    def play_video(self, video_id):
        from pychromecast.controllers.youtube import YouTubeController
        try:
            ctl = YouTubeController()
            self.cast.register_handler(ctl)
            self.cast.start_app(YOUTUBE_APP)
            for _ in range(20):
                if self.cast.app_id == YOUTUBE_APP:
                    break
                time.sleep(0.5)
            else:
                raise CastError("YouTube did not open on the Hub. Try again.")
            ctl.update_screen_id()  # waits up to 10 s
            if not ctl._screen_id:
                raise CastError("YouTube on the Hub did not answer. Try again.")
            lounge = _lounge(ctl._screen_id)
            lounge.play_video(video_id)
        except CastError:
            raise
        except Exception as e:
            log.exception("YouTube play failed")
            raise CastError(f"YouTube refused to play this ({type(e).__name__}).")
        try:  # best effort: youtube_end.py also copes with autoplay
            lounge.autoplay_off()
        except Exception as e:
            log.info(f"YouTube autoplay not switched off ({type(e).__name__})")

    def snapshot(self):
        """(app, state, idle_reason, content_id, position, length) as last reported."""
        m = self.cast.media_controller.status
        return (self.cast.app_id, m.player_state, m.idle_reason, m.content_id,
                m.adjusted_current_time, m.duration)

    def media_title(self):
        return self.cast.media_controller.status.title

    def volume(self):
        return round((self.cast.status.volume_level or 0) * 100)

    def set_volume(self, percent):
        self.cast.set_volume(percent / 100)

    def pause(self):
        self.cast.media_controller.pause()

    def resume(self):
        self.cast.media_controller.play()

    def quit(self):
        if self.cast.app_id == YOUTUBE_APP:  # never close someone else's app
            self.cast.quit_app()

    def close(self):
        if self.cast is not None:
            try:
                self.cast.disconnect(timeout=2)
            except Exception:
                pass
