# Christmas theme (December) — short design

**Intent:** festive look for the panel this December. UI only.

**Goals:** drifting snow (fewer flakes on phones); SVG Santa sleigh with reindeer crossing
diagonally about every 45 s, taking about 8 s; twinkling light string on the top edge;
Santa hat on the header title; "Merry Christmas" line on Home.

**Rules:** on automatically Dec 1 – Jan 6 (device date); ❄ header button turns it off,
remembered per device. Decorations never take taps. Hidden during smoke/earthquake alarm.
No animation under reduced motion or in a background tab.

**Non-goals:** no backend, relay, webhook or sound changes. No new libraries or images.

**Approaches:** (picked) canvas snow + hand-drawn inline SVG: sharp, light, recolourable.
Emoji: quicker, differs per device. GIF/video: heavy, hard to recolour.

**Parts:** `static/css/christmas.css`, `static/js/christmas.js`, include lines in
`templates/index.html`. Rest is the builder's choice.
