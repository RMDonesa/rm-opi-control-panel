# Cameras at another place (Redtop Main) on the home CCTV tab

Approved by the owner in chat on 2026-12-30, visible to everyone signed in.

**Why:** see Redtop Main (`10.0.10.200`, iCSee) next to the home cameras, without a second sign-in.

**Problem with the normal form:** an added camera streams all day (about 11 GB a day of Redtop's upload), listens
for the home person alarm, and is recorded in home's earthquake and fire recording.

## What it does
- Settings → CCTV → Add a camera has a tick "At another place". Addresses outside `10.0.100.x` are refused without it.
- Such a camera (`remote` in `config/cctv_cameras.json`):
  - streams only while watched (`sourceOnDemand` for both videos); HD is converted to H.264, 1280 wide
  - has full screen, move, positions, listen, talk, record and clips like the others
  - is not in the person alarm (the alarm never gets it), emergency recording, or the TV page
  - returns to its saved home once, after a move made from this dashboard. The Redtop panel only does that for its
    own moves. Repeating it would undo moves made at Redtop or in the iCSee app.

## Approaches
- **A tick in the existing form (picked):** small, uses the whole CCTV tab as it is.
- Copy Redtop's CCTV page: two CCTV pages to maintain.
- Embed the Redtop panel: second sign-in, not in the grid.

## Good to know
- Positions 1-4 and home are saved in the camera (places 10-14), the same ones the Redtop panel uses. Saving one here
  replaces it there too.
- Watching on both dashboards at once uses Redtop's upload twice (each has its own streams in go2rtc).
- `add-remote` is a new word for `nas/cctv_camera.sh`: an old copy on the NAS refuses it instead of streaming all day.

## Go-live (each step needs the owner's yes)
1. Copy `nas/cctv_camera.sh` to the NAS (`/mnt/cache_drive/appdata/cctv_clips/`), keeping the old one next to it.
2. Deploy the panel. Nothing changes until a camera is added.
3. Owner: Settings → CCTV → Add a camera: iCSee, name, `10.0.10.200`, the login, tick "At another place".
   Home cameras pause for a few seconds.
4. Check: first picture and HD start time, move, listen, talk, one recording; and that go2rtc lets go of the camera
   about 70 s after the last viewer leaves.

**Way back:** remove the camera in Settings first, then roll back the code. Older code does not know `remote` and
would put the camera in the person alarm.

**Not known until then:** whether the home Orange Pi reaches `10.0.10.200` (the form says so if not), and whether HD
and recording start in time over the link (HD took 13-14 s on the Redtop panel; the recorder waits 8 s).
