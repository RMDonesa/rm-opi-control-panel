"""Decides when a YouTube video on the Hub has ended. No network here, so it is testable.

Feed it one Cast status every few seconds. An answer must hold for CONFIRM_S before it
counts, because the status flickers between an ad and the video."""
YOUTUBE_APP = "233637DE"
HOME_APPS = (None, "", "E8C28D3C", "00000000-0000-0000-0000-000000000000")  # nothing open
NEAR_END_S = 20
CONFIRM_S = 4
START_S = 60  # give up if the video never started by then


class EndWatch:
    def __init__(self, video_id, now):
        self.video_id, self.started_at = video_id, now
        self.seen = self.near_end = False
        self._verdict, self._since = None, now

    def _look(self, app, state, idle_reason, content, pos, length, now):
        if app not in HOME_APPS and app != YOUTUBE_APP:
            return "lost" if self.seen or now - self.started_at > START_S else None
        ours = content == self.video_id
        active = app == YOUTUBE_APP and state in ("PLAYING", "BUFFERING", "PAUSED")
        if active and ours:
            self.seen = True
            # Worked out again on every status: a short ad is "near its end" too.
            self.near_end = bool(length) and pos >= length - NEAR_END_S
            return "ended" if length and pos >= length - 1 else None
        if not self.seen:
            return "lost" if now - self.started_at > START_S else None
        if active:  # another video: autoplay after ours, or one picked by hand
            return "ended" if self.near_end else None
        finished = ours and state == "IDLE" and idle_reason == "FINISHED"
        return "ended" if self.near_end or finished else "lost"

    def step(self, app, state, idle_reason, content, pos, length, now):
        """None while it is still going, 'ended' (hand over to Spotify) or 'lost'
        (stopped, or something else was started: leave the Hub alone)."""
        verdict = self._look(app, state, idle_reason, content, pos or 0, length or 0, now)
        if verdict != self._verdict:
            self._verdict, self._since = verdict, now
        return verdict if verdict and now - self._since >= CONFIRM_S else None
