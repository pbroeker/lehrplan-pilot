#!/usr/bin/env python3
"""Pflege des Lehrplan-Pilot. Braucht nur Python ab 3.9.

  python3 scripts/werkzeug.py index     Übersichten DE/index.md und DE/<Land>/index.md neu schreiben
  python3 scripts/werkzeug.py quellen   Quellenlinks aus scripts/quellen.json in alle inhalt.md eintragen
  python3 scripts/werkzeug.py pruefen   Struktur, Quellenangaben und Übersichten prüfen
  python3 scripts/werkzeug.py paket     ZIP-Dateien zum Hochladen in dist/ bauen
  python3 scripts/werkzeug.py paket DE/ST/Gymnasium/Biologie DE/ST/Gymnasium/Chemie
                                        ein eigenes Paket aus diesen Ordnern bauen
"""
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
LAENDER = json.loads((WURZEL / "scripts/laender.json").read_text(encoding="utf-8"))
MAX_KOPF = 60  # so viele Zeilen liest die KI im Paket zuerst; die Themenliste muss darin stehen
MAX_DATEIEN = 200  # claude.ai lehnt ZIP-Dateien mit mehr Dateien ab
QUELLEN = json.loads((WURZEL / "scripts/quellen.json").read_text(encoding="utf-8"))
ERLAUBT = re.compile(r"^(inhalt|vorbemerkungen|lernbereich-\d{2})\.md$")
JAHRGANG = re.compile(r"^(\d{2}(-\d{2})?|EF?|Q\d(-Q\d)?)$")
ART = {"wortlaut": "amtlicher Wortlaut", "zusammenfassung": "eigene Zusammenfassung"}
HINWEIS = "<!-- Automatisch erzeugt mit scripts/werkzeug.py index, nicht von Hand ändern. -->\n"


def ordner(pfad):
    return sorted(p for p in pfad.iterdir() if p.is_dir())


def plaene(land):
    """Liefert (Schulform, Fach, Jahrgang, [Fassungen]) für alle Pläne eines Landes."""
    for schulform in ordner(land):
        for fach in ordner(schulform):
            for jahrgang in ordner(fach):
                lehrplan = jahrgang / "lehrplan"
                if lehrplan.is_dir():
                    fassungen = [f.name for f in ordner(lehrplan)]
                    yield schulform.name, fach.name, jahrgang.name, fassungen


def vorhandene():
    return [k for k in LAENDER if (WURZEL / "DE" / k).is_dir()]


def index_land(kuerzel, eintraege=None):
    info = LAENDER[kuerzel]
    if eintraege is None:
        eintraege = list(plaene(WURZEL / "DE" / kuerzel))
    zeilen = [
        f"# {info['name']} ({kuerzel}): vorhandene Lehrpläne\n",
        HINWEIS,
        f"- **Pfad:** `DE/{kuerzel}/<Schulform>/<Fach>/<Jahrgang>/lehrplan/inhalt.md`; "
        "bei Fassungen in Klammern `…/lehrplan/<Fassung>/inhalt.md`",
        f"- **Art des Textes:** {ART[info['art']]}; Bedingungen in `DE/{kuerzel}/LIZENZ.md`",
        f"- **Amtliche Quelle:** {info['quelle']}",
    ]
    tabelle = {}
    for schulform, fach, jahrgang, fassungen in eintraege:
        text = jahrgang + (f" ({', '.join(fassungen)})" if fassungen else "")
        tabelle.setdefault(schulform, {}).setdefault(fach, []).append(text)
    for schulform, faecher in tabelle.items():
        zeilen += [f"\n## {schulform}\n", "| Fach | Jahrgänge |", "|---|---|"]
        zeilen += [f"| {fach} | {'; '.join(j)} |" for fach, j in faecher.items()]
    hinweise = WURZEL / "DE" / kuerzel / "inhalt.md"
    if hinweise.is_file():
        text = hinweise.read_text(encoding="utf-8").split("\n", 1)[1].strip()
        zeilen += ["\n## Hinweise zu diesem Land\n", text]
    return "\n".join(zeilen) + "\n"


def index_gesamt():
    da = vorhandene()
    zeilen = [
        "# Lehrpläne nach Bundesland\n",
        HINWEIS,
        "Die Kürzel sind die amtlichen Länderkürzel. Bei vorhandenen Ländern weiter mit `DE/<Kürzel>/index.md`.\n",
        "## Vorhanden\n",
        "| Kürzel | Land | Schulformen | Art des Textes |",
        "|---|---|---|---|",
    ]
    for k in da:
        formen = ", ".join(dict.fromkeys(p[0] for p in plaene(WURZEL / "DE" / k)))
        zeilen.append(f"| {k} | {LAENDER[k]['name']} | {formen} | {ART[LAENDER[k]['art']]} |")
    fehlt = [k for k in LAENDER if k not in da]
    if fehlt:
        zeilen += ["\n## Noch nicht vorhanden\n", "| Kürzel | Land | Amtliche Quelle |", "|---|---|---|"]
        zeilen += [f"| {k} | {LAENDER[k]['name']} | {LAENDER[k]['quelle']} |" for k in fehlt]
    return "\n".join(zeilen) + "\n"


def uebersichten():
    ziel = {WURZEL / "DE/index.md": index_gesamt()}
    for k in vorhandene():
        ziel[WURZEL / "DE" / k / "index.md"] = index_land(k)
    return ziel


def quelle_fuer(pfad):
    """Der längste passende Ordner in quellen.json gilt, z. B. NW/Gymnasium/Biologie/EF vor NW/Gymnasium/Biologie."""
    teile = [t for t in pfad.relative_to(WURZEL / "DE").parts[:-1] if t != "lehrplan"]
    for n in range(len(teile), 0, -1):
        if "/".join(teile[:n]) in QUELLEN:
            return QUELLEN["/".join(teile[:n])]
    return None


def quellen_eintragen():
    for datei in sorted((WURZEL / "DE").rglob("lehrplan/**/inhalt.md")):
        quelle = quelle_fuer(datei)
        if not quelle:
            continue
        neu = [f"- **Original:** {quelle['original']}"]
        if "updates" in quelle:
            neu.append(f"- **Updates:** {quelle['updates']}")
        zeilen = [z for z in datei.read_text(encoding="utf-8").split("\n")
                  if not z.startswith(("- **Original:**", "- **Updates:**"))]
        nach = [i for i, z in enumerate(zeilen) if z.startswith("- **Quelle:**")]
        if nach:
            zeilen[nach[0] + 1:nach[0] + 1] = neu
        else:  # Auswahlseite für Fassungen: Links vor die Tabelle
            i = next(i for i, z in enumerate(zeilen) if z.startswith("|"))
            zeilen[i:i] = neu + [""]
        text = re.sub(r"\n{3,}", "\n\n", "\n".join(zeilen))
        datei.write_text(text, encoding="utf-8")
    return 0


def pruefen():
    fehler = []

    def melde(pfad, text):
        fehler.append(f"{pfad.relative_to(WURZEL)}: {text}")

    for land in ordner(WURZEL / "DE"):
        if land.name not in LAENDER:
            melde(land, "unbekanntes Länderkürzel")
            continue
        if not (land / "LIZENZ.md").is_file():
            melde(land, "LIZENZ.md fehlt")
        for datei in sorted(p for p in land.rglob("*") if p.is_file()):
            teile = datei.relative_to(land).parts
            if len(teile) == 1:
                if teile[0] not in ("LIZENZ.md", "index.md", "inhalt.md"):
                    melde(datei, "gehört nicht in den Landesordner")
                continue
            if (len(teile) not in (5, 6) or not JAHRGANG.match(teile[2])
                    or teile[3] != "lehrplan" or not ERLAUBT.match(teile[-1])):
                melde(datei, "passt nicht zu Schulform/Fach/Jahrgang/lehrplan/[Fassung/]Datei.md")
                continue
            text = datei.read_text(encoding="utf-8")
            unterordner = ordner(datei.parent)
            if teile[-1] == "inhalt.md":
                if not re.search(r"^- \*\*Original:\*\* https?://\S+$", text, re.M):
                    melde(datei, "Zeile Original mit Link zur Quelle fehlt")
                for name in re.findall(r"\| `([^`]+)` \|", text):
                    if not (datei.parent / name).exists():
                        melde(datei, f"verweist auf fehlende Datei {name}")
                for nachbar in datei.parent.glob("*.md"):
                    if nachbar != datei and nachbar.name not in text:
                        melde(datei, f"nennt {nachbar.name} nicht")
                for u in unterordner:
                    if f"{u.name}/" not in text:
                        melde(datei, f"nennt die Fassung {u.name} nicht")
                if unterordner:
                    continue
            elif not (datei.parent / "inhalt.md").is_file():
                melde(datei, "inhalt.md fehlt im Ordner")
            if "- **Quelle:**" not in text:
                melde(datei, "Zeile Quelle fehlt")
            art = re.search(r"^- \*\*Art des Textes:\*\* (.*)$", text, re.M)
            if not art:
                melde(datei, "Zeile Art des Textes fehlt")
            elif not art.group(1).startswith(ART[LAENDER[land.name]["art"]]):
                melde(datei, f"für {land.name} ist nur „{ART[LAENDER[land.name]['art']]}“ vorgesehen")
            if land.name == "ST" and "- **Lizenz:** [CC BY-SA" not in text:
                melde(datei, "Lizenzzeile fehlt")
    for pfad, soll in uebersichten().items():
        if not pfad.is_file() or pfad.read_text(encoding="utf-8") != soll:
            melde(pfad, "veraltet, bitte „werkzeug.py index“ ausführen")
    for zeile in fehler:
        print(zeile)
    print(f"{len(fehler)} Fehler" if fehler else "Alles in Ordnung")
    return 1 if fehler else 0


def zusammengefasst(ordner_pfad):
    """Alle Dateien eines Plans als ein Text; die Übersicht nennt Zeilen statt nur Dateinamen."""
    uebersicht = (ordner_pfad / "inhalt.md").read_text(encoding="utf-8").strip().split("\n")
    kopf = {z for z in uebersicht if z.startswith("- **")}
    teile, zeile = [], len(uebersicht) + 2
    bereiche = {}
    for f in sorted(ordner_pfad.glob("*.md")):
        if f.name == "inhalt.md":
            continue
        text = [z for z in f.read_text(encoding="utf-8").strip().split("\n")
                if z not in kopf and not z.startswith("- **Wegweiser:**")]
        bereiche[f.name] = f"Zeilen {zeile}–{zeile + len(text) - 1}"
        teile += [""] + text
        zeile += len(text) + 1
    # Nur Tabellenzeilen ändern, damit die Zeilenzahl der Übersicht gleich bleibt.
    for i, z in enumerate(uebersicht):
        if z.startswith("|"):
            if i >= MAX_KOPF:
                sys.exit(f"{ordner_pfad}: Themenliste reicht über Zeile {MAX_KOPF} hinaus, MAX_KOPF erhöhen")
            uebersicht[i] = re.sub(r"`([\w-]+\.md)`", lambda m: bereiche.get(m.group(1), m.group(0)), z)
    return "\n".join(uebersicht + teile) + "\n"


def plan_dateien(quellen):
    """Eine Datei je Plan; reine Auswahlseiten für Fassungen entfallen, die Übersicht nennt sie."""
    return sorted(f for q in quellen for f in q.rglob("inhalt.md") if not ordner(f.parent))


def baue_paket(name, titel, quellen):
    """Schreibt ein ZIP mit angepasster SKILL.md, passender Übersicht und Lizenz."""
    inhalt = {}
    skill = (WURZEL / "SKILL.md").read_text(encoding="utf-8")
    beschreibung = (
        f"Lehrplan {titel}. Findet Kompetenzen und Inhalte nach Jahrgangsstufe und liest nur die nötigen "
        "Dateien. Verwenden, wenn jemand dazu Unterricht, Aufgaben, Klassenarbeiten oder Stoffverteilungspläne "
        "am Lehrplan ausrichtet oder nach Lehrplanvorgaben fragt."
    )
    skill = re.sub(r"^name: .*$", f"name: {name}", skill, count=1, flags=re.M)
    skill = re.sub(r"^description: .*$", lambda _: f"description: {json.dumps(beschreibung, ensure_ascii=False)}",
                   skill, count=1, flags=re.M)
    zusatz = f"""
**Dieses Paket enthält nur: {titel}.** Andere vorhandene Lehrpläne gibt es online unter der Adresse im Abschnitt „Wenn die Dateien nicht lokal vorliegen“.

**Hier steckt jeder Plan in einer einzigen Datei `inhalt.md`.** Das ändert die Schritte 3 und 4:

- Lies zuerst nur den Anfang: `head -n {MAX_KOPF} …/inhalt.md`. Die Themenliste nennt dort Zeilen statt Dateien.
- Lies dann nur diese Zeilen, z. B. `sed -n '40,75p' …/inhalt.md`, und nicht die ganze Datei.
- Bei Fächern mit Fassungen gleich `…/lehrplan/<Fassung>/inhalt.md` öffnen.
- Bei der Suche `grep -rniE` verwenden, dann siehst du die Zeilennummern.
"""
    skill = skill.replace("nur `lernbereich-05.md`, `-07.md` und `-08.md` lesen", "nur die Zeilen der passenden Themen lesen", 1)
    skill = skill.replace("\n## Ablage\n", zusatz + "\n## Ablage\n", 1)
    inhalt["SKILL.md"] = skill
    inhalt["LIZENZEN.md"] = (WURZEL / "LIZENZEN.md").read_text(encoding="utf-8")
    inhalt["DE/index.md"] = index_gesamt()
    laender = {q.relative_to(WURZEL).parts[1] for q in quellen}
    laender |= {k for k in vorhandene() if LAENDER[k].get("gemeinsam_mit") in laender}
    for land in sorted(laender):
        basis = WURZEL / "DE" / land
        auswahl = [p for p in plaene(basis)
                   if any((basis / p[0] / p[1] / p[2]).is_relative_to(q) or q.is_relative_to(basis / p[0] / p[1] / p[2])
                          for q in quellen)]
        inhalt[f"DE/{land}/index.md"] = index_land(land, auswahl)
        inhalt[f"DE/{land}/LIZENZ.md"] = (basis / "LIZENZ.md").read_text(encoding="utf-8")
    for f in plan_dateien(quellen):
        inhalt[f.relative_to(WURZEL).as_posix()] = zusammengefasst(f.parent)
    if len(inhalt) > MAX_DATEIEN:
        sys.exit(f"{name}: {len(inhalt)} Dateien, erlaubt sind {MAX_DATEIEN}. Bitte weniger Ordner wählen.")
    ziel = WURZEL / "dist" / f"{name}.zip"
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as z:
        for pfad, text in inhalt.items():
            z.writestr(zipfile.ZipInfo(f"{name}/{pfad}"), text.encode("utf-8"), zipfile.ZIP_DEFLATED)
    print(f"dist/{ziel.name}: {len(inhalt)} Dateien, {ziel.stat().st_size // 1024} KB")


def unterordner_namen(pfade):
    return sorted({p.name for pfad in pfade for p in ordner(pfad)})


def passt(quellen):
    return len(plan_dateien(quellen)) + 3 + 2 * len(quellen) <= MAX_DATEIEN


def landesgruppen():
    """Länder mit gemeinsamen Plänen (Feld „gemeinsam_mit“) kommen in dasselbe Paket."""
    da = vorhandene()
    for k in da:
        if LAENDER[k].get("gemeinsam_mit") not in da:
            yield [k] + [a for a in da if LAENDER[a].get("gemeinsam_mit") == k]


def kurz(text):
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        text = text.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def paket(auswahl):
    dist = WURZEL / "dist"
    if auswahl:
        dist.mkdir(exist_ok=True)
        quellen = [(WURZEL / a).resolve() for a in auswahl]
        for q in quellen:
            if not q.is_dir() or not q.is_relative_to(WURZEL / "DE") or len(q.relative_to(WURZEL).parts) < 3:
                sys.exit(f"Kein Lehrplan-Ordner: {q}")
        titel = "; ".join(f"{LAENDER[t[1]]['name']}, {', '.join(t[2:])}"
                          for t in (q.relative_to(WURZEL).parts for q in quellen))
        baue_paket("lehrplan-auswahl", titel, quellen)
        return 0
    shutil.rmtree(dist, ignore_errors=True)
    dist.mkdir()
    for gruppe in landesgruppen():
        name = " und ".join(LAENDER[k]["name"] for k in gruppe)
        kuerzel = "-".join(kurz(k) for k in gruppe)
        laender = [WURZEL / "DE" / k for k in gruppe]
        formen = unterordner_namen(laender)
        if passt(laender):
            faecher = unterordner_namen([l / f for l in laender for f in formen if (l / f).is_dir()])
            baue_paket(f"lehrplan-{kuerzel}", f"{name}: {', '.join(formen)}; Fächer {', '.join(faecher)}", laender)
            continue
        for form in formen:  # nur falls ein Land für ein einziges Paket zu groß wird
            quellen = [l / form for l in laender if (l / form).is_dir()]
            baue_paket(f"lehrplan-{kuerzel}-{kurz(form)}", f"{name}, {form}", quellen)
    return 0


def main():
    befehl = sys.argv[1] if len(sys.argv) > 1 else ""
    if befehl == "index":
        for pfad, text in uebersichten().items():
            pfad.write_text(text, encoding="utf-8")
            print(pfad.relative_to(WURZEL))
        return 0
    if befehl == "quellen":
        return quellen_eintragen()
    if befehl == "pruefen":
        return pruefen()
    if befehl == "paket":
        return paket(sys.argv[2:])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
