# Product

<!-- impeccable:product-schema 1 -->

## Platform

web (installable PWA)

## Users
- **Household members** (family), on phones: glance at solar/battery and which internet line is up, flip a few allowed devices, silence an emergency alarm, find a hotline or a Wi-Fi code. They see the member panel and whatever tabs the admin grants.
- **Admin (owner, licensed ECE)**, on phone and desktop: runs the whole house stack: relays, Tuya devices, fans, MikroTik hotspot enrollment and scripts, NAS/Unraid, backups, printers and print-cam, CCTV, voice alerts and TTS, settings.

## Product Purpose
One private control panel for a home in the Philippines running on an Orange Pi Zero 3: live solar and battery state, power metering, device and relay control, network and hotspot management, cameras, and emergency alerting (earthquake, fire/smoke). Success: members get the answer or the button they need in seconds; the admin can operate every system from one place.

## Operating Context
- Sign-in with Google; server returns a role (admin or member). Admin chooses each member's tabs and default tab.
- Used day and night, often from a phone in hand; during brownouts and emergencies too (solar/battery and alarms matter most then).
- Data sources: inverter/BMS, power meters, Tuya, MikroTik, NAS (go2rtc cameras), n8n/Flask webhooks on rmdonesa.com.

## Capabilities and Constraints
- Stack fixed: Flask + Jinja template, vanilla JS, prebuilt Tailwind (`static/css/tailwind.min.css`) plus `static/css/custom.css`. No framework change without agreement.
- Markup is also generated in `static/js/scripts.js`; JS relies on element ids and the `tab`, `tab-link`, `hidden` classes.
- Must work at 375px and desktop. Dark by default (owner's choice); light supported.
- Live data (solar, battery, relays) must show loading, error and stale states.
- Relay, smoke/earthquake and enrollment controls act on real devices: visual changes must not alter their behavior.

## Brand Commitments
- Name: RM OPi Control Panel ("OPi Panel" on the home screen).
- Dark theme is the default.

## Product Principles
1. Glance first: the member view answers "is power OK, is internet up, is anything wrong" without scrolling.
2. Emergencies are unmistakable and one tap away; nothing else competes with them.
3. Controls that touch real hardware look and behave like serious controls, with clear state.
4. Calm, consistent tool UI over decoration; the house is the content.
