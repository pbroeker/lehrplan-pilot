# Lehrplan-Pilot

Deutsche Lehrpläne als Skill für Claude und ChatGPT. Die KI schlägt Kompetenzen und Inhalte im Lehrplan nach und liest dabei nur die wenigen Dateien, die sie für die Frage braucht. Das spart Token und verhindert, dass sie Vorgaben aus dem Gedächtnis erfindet.

Fragen, die damit gehen:

- „Was steht im bayerischen Lehrplan für Biologie, Realschule, Klasse 5 zum menschlichen Körper?“
- „Plane eine Doppelstunde zu Säuren, Gymnasium Klasse 8, Sachsen-Anhalt, und nenne die passenden Kompetenzen.“

## Welche Lehrpläne sind dabei?

| Kürzel | Land | Text |
|---|---|---|
| BY | Bayern | amtlicher Wortlaut |
| ST | Sachsen-Anhalt | amtlicher Wortlaut |
| BE | Berlin | eigene Zusammenfassung |
| BB | Brandenburg | eigene Zusammenfassung; mit Berlin gemeinsame Pläne liegen unter `BE`, Oberstufe Deutsch, Englisch und Mathematik fehlen noch |
| NW | Nordrhein-Westfalen | eigene Zusammenfassung |
| SN | Sachsen | eigene Zusammenfassung |

Alle Schulformen, Fächer und Jahrgänge stehen in [DE/index.md](DE/index.md) und den Übersichten der Länder. Weitere Länder folgen.

Wo das Land die Weitergabe erlaubt, steht hier der Wortlaut. Sonst steht hier eine inhaltsgleiche Zusammenfassung in eigenen Worten mit Quellenangabe. **Verbindlich ist immer nur der amtliche Lehrplan.**

## Installieren

### Claude im Browser oder in der App

1. Unter [Releases](https://github.com/pbroeker/lehrplan-pilot/releases/tag/pakete) das ZIP für dein Bundesland herunterladen, zum Beispiel `lehrplan-by.zip` für Bayern. Berlin und Brandenburg teilen sich `lehrplan-be-bb.zip`. Nicht „Download ZIP“ auf der Startseite nehmen: claude.ai lehnt ZIP-Dateien mit mehr als 200 Dateien ab.
2. In den Einstellungen unter „Capabilities“ die Codeausführung einschalten.
3. In der Seitenleiste „Plugins“ öffnen, „Add“ und „Upload plugin“ wählen und das ZIP hochladen. Heißt der Punkt bei dir „Customize“, dann über „Skills“, „+“ und „Upload a skill“.

Das geht laut [Anleitung von Anthropic](https://support.claude.com/en/articles/12512180-use-skills) in allen Tarifen, auch im kostenlosen.

### ChatGPT

1. Dasselbe ZIP herunterladen.
2. „Plugins“ öffnen, dort „Skills“, dann „Add“ und „Upload from your computer“ ([Anleitung von OpenAI](https://help.openai.com/en/articles/20001066-skills)).

Welche Tarife das können, gibt OpenAI uneinheitlich an: Die [Preisseite](https://chatgpt.com/pricing) nennt Skills auch bei Free, Go, Plus und Pro, die Hilfeseite nur Business, Enterprise, Healthcare und Edu. Fehlt der Menüpunkt, lege ein Projekt an, lade die `SKILL.md` aus dem ZIP hinein und schreibe in die Projektanweisungen: „Folge SKILL.md. Rufe die Lehrplandateien über die dort genannte Internetadresse ab.“ Ob ChatGPT die Dateien so zuverlässig abruft, ist noch nicht getestet.

### Claude Code und Codex

Hier kann der Skill alle Länder auf einmal enthalten:

```bash
git clone https://github.com/pbroeker/lehrplan-pilot ~/.claude/skills/lehrplan-pilot   # Claude Code
git clone https://github.com/pbroeker/lehrplan-pilot ~/.agents/skills/lehrplan-pilot   # Codex
```

### Eigene Auswahl

Ein Paket enthält alle Schulformen und Fächer eines Landes. Wer nur bestimmte Fächer oder mehrere Länder in einem Paket möchte, baut es selbst:

```bash
python3 scripts/werkzeug.py paket DE/BY/Realschule/Biologie DE/BY/Realschule/Chemie
```

## Aufbau

```
DE/<Land>/<Schulform>/<Fach>/<Jahrgang>/lehrplan/
├── inhalt.md            Wegweiser: welches Thema steht in welcher Datei
├── vorbemerkungen.md    übergreifende Kompetenzen, nur wenn vorhanden
└── lernbereich-01.md    ein Thema je Datei
```

- **Land** ist das amtliche Länderkürzel, zum Beispiel `BY` für Bayern, `ST` für Sachsen-Anhalt und `NW` für Nordrhein-Westfalen.
- **Jahrgang** ist eine Klasse (`08`), eine Spanne (`07-10`) oder eine Phase der Oberstufe (`E`, `Q1-Q4`), je nachdem, wie das Land plant.
- Gibt es mehrere Fassungen, etwa grundlegendes und erhöhtes Niveau, liegt unter `lehrplan/` je ein Unterordner.
- In den ZIP-Paketen steckt jeder Plan in einer einzigen `inhalt.md`, weil claude.ai die Zahl der Dateien begrenzt. Die Themenliste nennt dort die Zeilen, die zu lesen sind. Am Text ändert das nichts.
- Die Nummern der einzelnen Punkte, etwa `B5/6-1-K1`, sind selbst vergeben und nicht amtlich.

## Woher die Texte kommen und wie sie aktuell bleiben

Jede `inhalt.md` nennt unter `Original` den Link zur amtlichen Quelle, möglichst direkt zum Lehrplan. Unter `Updates` steht, wo das Land neue Fassungen veröffentlicht. Alle Links werden an einer Stelle gepflegt, in [scripts/quellen.json](scripts/quellen.json).

## Mitmachen: ein Land oder Fach ergänzen

1. Dateien nach dem Aufbau oben ablegen, dazu `DE/<Land>/LIZENZ.md`, und das Land in [LIZENZEN.md](LIZENZEN.md) und der Tabelle oben eintragen.
2. In jeder Datei `Quelle` und `Art des Textes` angeben.
3. Den Link zum amtlichen Lehrplan in [scripts/quellen.json](scripts/quellen.json) eintragen.
4. Ausführen: `python3 scripts/werkzeug.py quellen`, dann `index` und `pruefen`.

Bitte keine Original-PDFs und kein Material von Schulbuchverlagen einreichen. Wortlaut geht nur, wenn die Erlaubnis belegt ist. Welche Länder das betrifft, steht in [scripts/laender.json](scripts/laender.json).

## Lizenz

Skill und Skripte stehen unter MIT, unsere Zusammenfassungen unter [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de). Für die Lehrpläne im Wortlaut gelten die Bedingungen des Landes, bei Sachsen-Anhalt CC BY-SA. Alles Nähere steht in [LIZENZEN.md](LIZENZEN.md).

Dies ist ein privates Projekt und kein Angebot der Kultusministerien.
