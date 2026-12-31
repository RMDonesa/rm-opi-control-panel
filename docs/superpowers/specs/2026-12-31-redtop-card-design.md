# Redtop card on the Home tab

**Status: approved by the owner on 2026-12-31.** Date: 2026-12-31.

**Why:** the owner wants to see at home whether Redtop is fine, without opening its panel. Today nothing at home reports that Redtop is offline; the NAS warns only after 3 days without a backup.

## Goals
1. One card on Home, admin only: online or not, and the few numbers that show if all is normal.
2. An alert when Redtop goes offline, and one when it is back.
3. A link to the Redtop panel for everything else.

**Not included:** any control of Redtop (relays, plugs, scripts, refunds, approvals, Collect), names, codes or MAC addresses of boarders, graphs, and members seeing the card.

**Must never happen:** an old or missing number shown as current, "0" shown for "not known", Home getting slower or failing because Redtop does not answer.

## Approaches
| Way | Trade-off |
| --- | --- |
| **A. One read-only summary from the Redtop panel (recommended 2026-12-31, the owner then asked for its design)** | Everything in one small answer, Redtop's own rules stay in one place. Needs a small change in both projects |
| B. Home reads the Redtop router itself | Nothing to change at Redtop, but no sales, coin slots, vouchers or backups |
| C. Copy the controls to home | Two versions of the same safety checks to keep up |

## The card
```
[Redtop] Boarding house              Open panel >
* Online                          checked 1 min ago
Users online  31          WiFi points  3 of 4 up
Sales today   ₱47         This month   ₱5,079
! WiFi 5 is not answering
v Details
   Router up 12 days      Backup modem  off
   Last backup  today 02:40
   Vouchers left  ₱5: 40   ₱20: 12   ₱50: 3
```
- Placed right after Internet. Its own heading chip, the same row style as "Network details".
- Trouble lines appear only when there is trouble: access point down, coin slot, new certificate, backup old or failed, backup modem on, vouchers at 5 or fewer for a price.
- A part Redtop could not read shows "not known".
- States: loading; live; stale (last numbers dimmed, "from 14:05", after 10 minutes); offline with since when. No last numbers yet: only the state.
- 375 px and desktop, dark, light and lite. No new animation.

## Online or not
Home checks once a minute in the background, without logging in anywhere: does the panel answer `/healthz`, and does the router accept a connection.

| Panel | Router | Shown |
| --- | --- | --- |
| yes | yes | Online |
| no | yes | The Orange Pi is not answering |
| yes | no | The router is not answering home |
| no | no | Redtop cannot be reached (power, internet or Tailscale; home cannot tell which) |

- When home's own internet is down: "not known", and no alert.
- Alert after 5 failed checks in a row, once. "Redtop is back" once, with how long it was away. A dashboard restart does not repeat it.
- New group "Redtop" in Settings, Where alerts go. It starts as a phone alert (ntfy) for the admin only, no voice.
- No second alert for coin slots or backups: Redtop's bot and the NAS already send those.

## What Redtop sends
New route `GET /api/summary` on the Redtop panel, for home's existing sync token (`DEVICE_TOKEN_SYNC`, both already have it) and the owner. Refused through Cloudflare, like the other device routes. Read-only.

Parts, each `null` when it cannot be read, so one failure never hides the rest: router (uptime, users), access points (name, state), backup modem, backup (state, time), vouchers left per price, coin slot trouble, sales (today, month, last checked).

- The answer is kept 60 seconds at Redtop, so several open pages cause one router login a minute at most.
- Home asks only while an admin has Home open; home keeps the last answer for the stale state.
- Slow parts have a limit; the whole answer comes within 10 seconds.
- **Sales come from the new Sales tab's own records** (`feat/sales-tab`), never counted a second time here. `RM_Refund` stays out of the totals, as there. Until that tab is live, the two sales numbers are not on the card.

## Order of work
1. **Home alone:** the check, the alert, and a card with online state, users and router uptime from what home can already read. Useful without touching Redtop.
2. **Redtop:** `/api/summary`, in the Redtop project, after the Sales tab is finished, because both change `app/main.py` and `app/access.py`.
3. **Home:** the remaining rows. Until step 2 is live they are absent, not empty.

Each step is deployed only with the owner's yes.

## Tests
Made-up Redtop: every row of the table above, home's internet down, one blip, a restart during an outage, a slow or broken answer, a `null` part, unknown extra fields, text from Redtop shown as text only, member and signed-out users refused. Then the card in a browser at 375 px and desktop, dark, light and lite.

## Left to the builder
File names, exact wording, icons. New files under 250 lines; a new `.py` file also goes in the compose `volumes`, and the new route in `access_control.py`.
