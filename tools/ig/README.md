# Instagram-Baukasten

- `reel.py plan/<woche>.json all <ausgabe>`: Reels (1080x1920, 30 fps, ohne Ton) + Cover + Vorschau
- `stories.py plan/<woche>.json <ausgabe>`: eine Story pro Tag
- `style.py`: Schriften, Farben, sichere Zonen
- `plan/`: ein Thema pro Woche, alles auf Englisch

Stile: `guide` (gelbes FREE-GUIDE-Format, COMMENT-Keyword) und `ed` (Serifen-Hook).
Regeln: Hook ab Bild 1, kein Text unter y 1450, kein Text auf Gesichtern, nichts erfinden, jedes Reel genau ein Auslöser (COMMENT, SAVE oder SHARE).
Braucht: python3 mit opencv und playwright, ffmpeg, Chrome.

## Look „Nine Keys“ (gültig seit 30.12.2026, ersetzt alles Frühere)
Vorgaben von Noel: ästhetisch wie @lost.europe und @littlebluedoor.travel (nicht kopieren), sehr große Schrift, Farbe, dazu das Spielerische mit Klopfen, Tür, Schlüsselloch und weicher Glocke im Tempo der schnellen Reels.
- `brand.py`: Logo, Farben und Namen der neun Schlüssel, Schriften (Instrument Serif groß, Instrument Sans klein), Seite mit Schlüsselloch
- `logo.py <ausgabe>`: Logo in allen Varianten (SVG und PNG), braucht `pip install brotli`
- `keyreel.py plan/<datei>.json <ausgabe> [id] [--check]`: Reels. Vorlage `plan/2027-W01-keys.json`. `--check` zeigt Standbilder, immer zuerst nutzen.
  - `open`: Farbseite mit Hook (`small`, `big`, `after`), `type: door` für die Tür, `fx: drunk` für das Doppelbild. `peek: [u, v, größe]` setzt das Motiv ins Loch, `peekout` am Schluss.
  - Pro Textblock 1 bis 3 schnelle Schnitte (0,7 bis 1,2 s), `via: 1` = nächstes Bild wächst aus dem Schlüsselloch, `drop` schiebt das Foto nach unten, damit der Text nie auf einem Gesicht liegt.
  - Karten: `card: mail|1`, `notes`, `bill|Zeile;Betrag|=Summe;Betrag`, `review|1`, `quote|Titel|Satz|Größe`
  - Ton entsteht von selbst: zweimal klopfen, dann die kleine Kirchenglocke (Grundton 392 Hz, nichts über 1,2 kHz, Spitze unter -11 dB)
- `cover.py <ausgabe> [id]`: Titelbilder. A = Foto mit getöntem Himmel, B = Schlüsselloch, D = offene Tür. `cover.py <ausgabe> highlights` zeichnet die Highlight-Bilder.
- `keystory.py plan/<datei>.json <ausgabe> [id] [--check]`: Storys Mo bis So, immer Tür mit Wochentag und Datum, 7,5 s. Vorlage `plan/2027-W01-keystorys.json`
- `keycarousel.py <ausgabe>`: Karussell „5 sentences that open doors“
- Hook: höchstens 7 Wörter, ab Bild 1, behauptet etwas scheinbar Unmögliches. Nach 1,3 s öffnet sich das Loch, dann sofort die Auflösung.
- Der Mann am Manneken Pis ist nicht freigegeben: nur die Figur zeigen.
- Schlüssel und Schlösser sind nur Gestaltung: keine Aussagen zu Technik oder Sicherheit in Hotels, nie den Arbeitgeber nennen.

## Ältere Werkzeuge (nur noch als Bausteine)
`cut.py`, `dooreel.py`, `frontdesk.py`, `doors.py`, `reel.py`, `stories.py`, `carousel.py`: liefern Hilfsfunktionen, ihr Look (Anton, gelber Marker, dunkle Türen) wird nicht mehr genutzt.
`/safe/` = Ziele-Safe (Ziele bleiben verschlüsselt im Browser)
