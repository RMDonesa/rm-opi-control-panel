# YouTube links on the Nest Hub (design)

**Why:** play own 1-hour lullabies from the same Home buttons as Spotify, with the
speaker switched on automatically, then carry on with Spotify when the video ends.

**What the user sees**
- Settings > Spotify > quick commands accept a YouTube video link. The Home play box does too.
- Tap: speaker on, Bluetooth wait, video plays once in the Hub's YouTube app.
- Play/pause, stop and volume work. Shuffle, previous and next are hidden.
- When the video ends, Spotify starts. Setting "After a YouTube video": continue the last
  Spotify music (default), one of the Spotify quick commands, or nothing.
- Pressing Stop, or starting something else on the Hub, never starts Spotify.

**Rules**
- YouTube playing counts as activity, so idle auto-off cannot cut a video short.
- The hand-over does not switch the speaker plug on again, and does not take Spotify away
  from another device that is playing.
- No repeat. YouTube autoplay is asked to stay off; if another video starts anyway, that
  counts as the end.
- A dashboard restart during a video picks the watch up again (`data/youtube_hub.json`).

**Approaches:** (1) the Hub's own YouTube app over Cast: any link, unofficial, may show ads
- **chosen**; (2) audio files served by the Pi: no ads, but every file is added by hand.

**Parts:** `youtube_hub.py` (link, play, controls, watcher), `youtube_end.py` (decides when a
video has ended; no network), `youtube_after.py` (Spotify hand-over). Routes unchanged:
`/api/spotify/play|control|now` ask YouTube first. Uses pychromecast 13.1.0, already installed.

**Not in scope:** YouTube playlists, repeat, voice-started YouTube videos.
