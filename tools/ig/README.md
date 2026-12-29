# Instagram-Baukasten

- `reel.py plan/<woche>.json all <ausgabe>`: Reels (1080x1920, 30 fps, ohne Ton) + Cover + Vorschau
- `stories.py plan/<woche>.json <ausgabe>`: eine Story pro Tag
- `style.py`: Schriften, Farben, sichere Zonen
- `plan/`: ein Thema pro Woche, alles auf Englisch

Stile: `guide` (gelbes FREE-GUIDE-Format, COMMENT-Keyword) und `ed` (Serifen-Hook).
Regeln: Hook ab Bild 1, kein Text unter y 1450, kein Text auf Gesichtern, nichts erfinden, jedes Reel genau ein Auslöser (COMMENT, SAVE oder SHARE).
Braucht: python3 mit opencv und playwright, ffmpeg, Chrome.
