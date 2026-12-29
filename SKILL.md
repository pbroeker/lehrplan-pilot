---
name: lehrplan-pilot
description: Findet Vorgaben aus deutschen Lehrplänen (Kompetenzen, Inhalte, Stundenzahlen) nach Bundesland, Schulform, Fach und Jahrgangsstufe und liest dabei nur die nötigen Dateien. Verwenden, wenn jemand Unterricht, Stundenentwürfe, Aufgaben, Klassenarbeiten oder Stoffverteilungspläne an einem Lehrplan ausrichtet, nach Lehrplan, Bildungsplan, Kernlehrplan, Fachlehrplan, Rahmenlehrplan oder Kerncurriculum fragt oder wissen will, was in einer Klasse dran ist. Use for German state school curricula.
license: MIT für Skill und Skripte; Lehrpläne je Land, siehe LIZENZEN.md
---

# Lehrplan-Pilot

Lehrpläne deutscher Bundesländer als kleine Markdown-Dateien. Lies von oben nach unten und nie einen ganzen Ordner.

## Ablage

`DE/<Land>/<Schulform>/<Fach>/<Jahrgang>/lehrplan/[<Fassung>/]`

- **Land:** amtliches Kürzel. BW Baden-Württemberg, BY Bayern, BE Berlin, BB Brandenburg, HB Bremen, HH Hamburg, HE Hessen, MV Mecklenburg-Vorpommern, NI Niedersachsen, NW Nordrhein-Westfalen, RP Rheinland-Pfalz, SL Saarland, SN Sachsen, ST Sachsen-Anhalt, SH Schleswig-Holstein, TH Thüringen.
- **Jahrgang:** zweistellig, `08` oder als Spanne `07-10`. Klasse 8 kann also in `08`, `07-08` oder `07-10` stehen. In der Oberstufe auch `E` oder `EF` (Einführungsphase) und `Q1-Q4` (Qualifikationsphase).
- **Schulform:** Manche Pläne gelten für mehrere Schulformen. Der Ordner heißt dann etwa `Jahrgangsstufen-1-10` oder `Oberstufe`.
- **Fach:** heißt je nach Land anders oder steckt in einem Verbund. In Bayern gehört Biologie am Gymnasium in 5 bis 7 zu `Natur-und-Technik`.
- **Fassung:** gibt es nur manchmal, etwa `grundlegend` und `erhoeht` oder `hauptschulabschluss` und `realschulabschluss`.

## Vorgehen

1. **Angaben klären:** Land, Schulform, Fach, Jahrgang, bei Bedarf Fassung. Nutze, was aus dem Gespräch hervorgeht. Frag nur nach, was fehlt und das Ergebnis ändert, und zwar in einer einzigen Frage.
2. **`DE/<Land>/index.md` lesen.** Dort stehen alle vorhandenen Fächer und Jahrgänge und, falls nötig, Hinweise zum Land. Berlin und Brandenburg teilen sich viele Pläne: Sie liegen unter `DE/BE/`, aber nicht jeder gilt auch für Brandenburg. Prüfe dort die Zeile `Gilt für`. Fehlt der Ordner des Landes, lies `DE/index.md`: Dort steht der Link zur amtlichen Quelle.
3. **`inhalt.md` im passenden Ordner lesen.** Sie nennt die Themen und die Datei zu jedem Thema. Verweist sie auf mehrere Fassungen, lies danach die `inhalt.md` der passenden Fassung.
4. **Nur die passenden `lernbereich-XX.md` lesen,** meist eine, bei Querschnittsthemen zwei oder drei. `vorbemerkungen.md` nur, wenn es um übergreifende Kompetenzen oder Kürzel wie `UF1` geht.

Ist unklar, wo ein Thema steht, such danach, statt Dateien der Reihe nach zu öffnen:

```bash
grep -rliE "fotosynthese|photosynthese" DE/ST/Gymnasium/Biologie
```

Such mit Wortstämmen und beiden Schreibweisen. Kein Treffer heißt noch nicht, dass das Thema fehlt: Prüfe dann die Themenliste in `inhalt.md`.

**Wenn die Dateien nicht lokal vorliegen,** du aber Webseiten abrufen kannst, gelten dieselben Schritte und Pfade unter
`https://raw.githubusercontent.com/pbroeker/lehrplan-pilot/main/`, zum Beispiel `…/main/DE/ST/index.md`.

## Regeln für die Antwort

- **Nichts ergänzen.** Gib als Lehrplanvorgabe nur aus, was in den Dateien steht. Eigene Ideen für den Unterricht kennzeichnest du als Vorschlag.
- **Fehlt ein Lehrplan, sag das** und nenne die amtliche Quelle aus `DE/index.md`. Ersetze ihn nicht aus dem Gedächtnis und nicht durch ein anderes Land.
- **Wortlaut oder Zusammenfassung:** Im Kopf jeder Datei steht `Art des Textes`. Nur „amtlicher Wortlaut“ darfst du als Zitat wiedergeben. Bei „eigene Zusammenfassung“ weist du darauf hin, dass für Zitate das Original nötig ist.
- **Quelle nennen:** Lehrplan und Stand aus der Zeile `Quelle`, dazu die Nummern der verwendeten Punkte, z. B. `B5/6-1-K1`. Die Nummern stammen aus diesem Projekt, nicht aus dem amtlichen Lehrplan, und gelten nur innerhalb ihres Ordners. In Dokumenten, die weitergegeben werden, reicht daher die amtliche Quelle.
- **Lizenz beachten:** Wer Lehrplantext weitergibt, findet die Bedingungen in `DE/<Land>/LIZENZ.md`.
- **Stand:** Lehrpläne ändern sich. Steht im Kopf eine Zeile `Gültigkeit` mit einer kommenden Ablösung, weise darauf hin, wenn sie den gefragten Zeitraum betrifft. Dasselbe gilt, wenn dort steht, dass eine neuere Fassung in Kraft ist. Wenn es auf die aktuelle Fassung ankommt, nenne den Link aus `Original` in der `inhalt.md`.

## Beispiel

„Was muss ich in Sachsen-Anhalt am Gymnasium in Klasse 8 zu Säuren machen?“

1. `DE/ST/index.md` → Gymnasium, Chemie, `07-08`
2. `DE/ST/Gymnasium/Chemie/07-08/lehrplan/inhalt.md` → Themenliste
3. nur `lernbereich-05.md`, `-07.md` und `-08.md` lesen (dort geht es um Säuren) und mit Nummern und Quelle antworten
