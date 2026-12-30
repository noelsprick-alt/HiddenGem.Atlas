# Instagram-Baukasten

- `reel.py plan/<woche>.json all <ausgabe>`: Reels (1080x1920, 30 fps, ohne Ton) + Cover + Vorschau
- `stories.py plan/<woche>.json <ausgabe>`: eine Story pro Tag
- `style.py`: Schriften, Farben, sichere Zonen
- `plan/`: ein Thema pro Woche, alles auf Englisch

Stile: `guide` (gelbes FREE-GUIDE-Format, COMMENT-Keyword) und `ed` (Serifen-Hook).
Regeln: Hook ab Bild 1, kein Text unter y 1450, kein Text auf Gesichtern, nichts erfinden, jedes Reel genau ein Auslöser (COMMENT, SAVE oder SHARE).
Braucht: python3 mit opencv und playwright, ffmpeg, Chrome.

## Schnelle Reels und Titelbilder (gültig seit 30.12.2026)
Vorgaben von Noel: Hook sitzt in den ersten 2 Sekunden, nichts sieht nach KI aus, Titelbild trägt die Botschaft, keine schrillen Töne.
- `python3 cut.py plan/<datei>.json <ausgabe> [id] [--check]`: Reels aus echtem Material. `--check` zeigt Standbilder in Sekunden, immer zuerst nutzen. Vorlage: `plan/2027-W01-cut.json`
- Hook: Text steht ab Bild 1, das Reizwort kommt nach 0,4 bis 0,8 s im gelben Marker, 3 Schnitte in 2,3 s, danach sofort die Auflösung. 9 bis 14 s gesamt.
- Zwei Hooks pro wichtigem Reel (`_B`), damit Noel sie als Test-Reels gegeneinander posten kann.
- `python3 cover.py <ausgabe> [id]`: Titelbilder. Rotes Klebeband = HOTEL SECRET, schwarzes = HONEST CHECK, Notizzettel = 9 TO 5 TRIPS, gelb = FREE GUIDE. Immer Anton, gelber Marker, roter Stift, möglichst Noel im Bild.
- Text nie auf Gesichtern, nichts unter y 1500. Der Mann am Manneken Pis ist nicht freigegeben: nur die Figur zeigen.
- Ton: weiche Glocke mit 466 Hz, nur bei Hotel-Reels. Musik legt Noel in der App darunter.

## Türen (nur noch für Storys)
- `frontdesk.py stories plan/<woche>-frontdesk.json <ausgabe>`: Di STAFF ONLY, Do ROOM SERVICE, So GUEST BOOK als Zusatz zu den Storys aus `stories.py`
- Keine gerenderten Türen in Reels.
- `/safe/` = Ziele-Safe (Ziele bleiben verschlüsselt im Browser)
