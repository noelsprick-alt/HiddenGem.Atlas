# Instagram-Baukasten

- `reel.py plan/<woche>.json all <ausgabe>`: Reels (1080x1920, 30 fps, ohne Ton) + Cover + Vorschau
- `stories.py plan/<woche>.json <ausgabe>`: eine Story pro Tag
- `style.py`: Schriften, Farben, sichere Zonen
- `plan/`: ein Thema pro Woche, alles auf Englisch

Stile: `guide` (gelbes FREE-GUIDE-Format, COMMENT-Keyword) und `ed` (Serifen-Hook).
Regeln: Hook ab Bild 1, kein Text unter y 1450, kein Text auf Gesichtern, nichts erfinden, jedes Reel genau ein Auslöser (COMMENT, SAVE oder SHARE).
Braucht: python3 mit opencv und playwright, ffmpeg, Chrome.

## The Front Desk (ab 30.12.2026, festes Format)
- `frontdesk.py stories plan/<woche>-frontdesk.json <ausgabe>`: Tür-Storys, `frontdesk.py reels … [id]`: Tür-Reels mit Ton
- `doors.py`: Türen je Wochentag: Mo CHECK-IN, Di STAFF ONLY, Mi WAKE-UP CALL, Do ROOM SERVICE, Fr DO NOT DISTURB, Sa LOST & FOUND, So GUEST BOOK
- Story-Arten: `hang` (Schild), `keyhole` (Rätselfoto), `open` (Tür offen, Auflösung)
- `carousel.py <ausgabe>`: Karussell 1080x1350 im selben Look
- Zimmernummer = Datum (TTMM). Titel höchstens 12 Wörter, Zusatz höchstens 14, immer ein Sticker.
- `/safe/` = Ziele-Safe (Ziele bleiben verschlüsselt im Browser), `/keys/` + `data/keys.json` = 27 Keys. `keys/` ist auf noindex und nicht verlinkt, bis der erste Schlüssel liegt.
