---
version: 1
slug: "templates-index-html"
primary_target: "templates/index.html"
related_targets: []
---

# Surface: control panel shell + member panel (templates/index.html)

Mode: Operate. Audience: family on phones (member panel), admin on phone + desktop (all tabs).
Scope of this pass: global tokens/type for every tab; real rework of shell + nav, login, member panel, Solar, Relays.

## Direction contract
THESIS: The house is a metro network. Every system is a line with its own colour, and the panel reads like station wayfinding at night: you always know which line you are on and what the next stop is. It refuses the default dark-slate dashboard of identical glowing cards with emoji headings and one teal accent.
OWN-WORLD: Night-platform ground (deep blue-black, slightly warm), signage-white ink, line colours used at full strength as functional colour: Power amber, Network blue, Safety red, Cameras violet, Devices green, System grey. Overpass (highway/wayfinding sans) for all text, tabular numerals for data. Line chips (round-ended colour bar + code) mark sections; surfaces are flat panels with 1px rules, radius 12px, no glows, no gradients.
STORY: A member opens it and immediately sees whether power and internet are OK and whether any alarm is live; the admin moves line by line to operate each system.
FIRST VIEWPORT: Top bar: panel name left, live clock/status right. Below, the line selector: horizontally scrollable tabs grouped by line, each with its colour stub; active tab underlined in its line colour. Member panel leads with the Power line strip: PV -> Battery -> Load -> Grid drawn as a metro line with four stations, live values under each, station filled when active, then internet status, then quick controls. Emergency alarm stop is a full-width red Safety-line control at the top only while relevant.
FORM: assigned direction (grounded candidate 3 of 7, Manila LRT/MRT wayfinding), seed:9ec48b0037742eac. Raises: from acetate tab board, the active tab's line colour runs through the page header; from split-flap board, lists are ruled rows that change state without breaking the grid.
Signature move: the Power line diagram with live stations and a moving flow segment showing energy direction.
FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
