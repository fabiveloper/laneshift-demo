# LANESHIFT Demo

LANESHIFT ist eine Autorennbahn-Simulation in Unity mit einem KI-Gegner, dem Ghost. Der Ghost hat per Reinforcement Learning selbst fahren gelernt und fährt auch auf Strecken, die er nie gesehen hat. Vorbild ist eine Carrera-Digital-132-Bahn.

Entstanden ist LANESHIFT als Forschungsprojekt im Masterstudiengang Angewandte Informatik an der Hochschule Esslingen, am Fraunhofer-Anwendungszentrum KEIM.

![LANESHIFT](docs/images/titelbild.jpg)

## Zwei Wege in dieses Repo

| Ihr wollt … | Dann … |
|---|---|
| **gegen den Ghost fahren** | ladet die kostenlose Demo unter [Releases](../../releases/latest) herunter, siehe [Demo spielen](#demo-spielen) |
| **selbst eine KI trainieren** | geht in den Ordner [`mini-rennbahn`](mini-rennbahn), siehe [Selbst eine KI trainieren](#selbst-eine-ki-trainieren) |

## Demo spielen

Die Demo gibt es kostenlos für Windows, macOS und Linux unter **[Releases](../../releases/latest)**.

**Inhalt der Demo:**
- Die Standardstrecke, nachgebaut nach einer echten Carrera-Digital-132-Bahn
- Freies Fahren gegen den Ghost, Speed- und Brakelevel von 1 bis 10
- Bis zu 3 Autos: ein eigenes Auto und 2 KIs oder 3 KIs
- Handy als Controller im selben WLAN (1 Handy)
- Welt: Hobbyraum

Rennmodus, weitere Strecken und Welten, der Nachtmodus sowie Mehrspieler mit mehreren Handys gibt es nur in der Vollversion. Im Menü sind diese Funktionen sichtbar, aber ausgegraut.

### Starten

1. Passende ZIP-Datei aus den Releases herunterladen und entpacken.
2. Starten:
   - **Windows:** `LANESHIFT.exe` doppelklicken. Erscheint eine SmartScreen-Warnung: „Weitere Informationen“, dann „Trotzdem ausführen“.
   - **macOS:** Die App ist nicht signiert. Beim ersten Start mit Rechtsklick auf die App „Öffnen“ wählen und bestätigen. Meldet das Spiel danach, dass es die Konfiguration nicht lesen darf, im Terminal einmal `xattr -cr LANESHIFT.app` im entpackten Ordner ausführen.
   - **Linux:** Im Terminal einmal `chmod +x LANESHIFT.x86_64` ausführen, danach starten.

Der Ordner `Config` muss neben `LANESHIFT.exe`, `LANESHIFT.app` bzw. `LANESHIFT.x86_64` liegen bleiben, darin stehen Einstellungen und Strecken.

### Steuerung

Euer eigenes Auto steuert ihr direkt im Spiel über die Bedienleiste oben oder mit dem Handy. Fürs Handy kommen Handy und PC ins selbe WLAN, dann im Spiel den Mehrspieler-Bildschirm öffnen und den QR-Code mit dem Handy scannen. Mit der Tastatur steuert ihr die Kamera:

| Taste | Funktion |
|---|---|
| `Esc` (Gamepad: Start) | Menü öffnen und schließen |
| `C` | Kameraposition wechseln |
| `1` bis `3` | Kamera auf Auto 1 bis 3 |
| `W` `A` `S` `D` | freie Kamera bewegen |
| rechte Maustaste halten und Maus bewegen | umschauen |

## Selbst eine KI trainieren

![Mitmach-Rennen: drei Lernstände der KI auf der Übungsstrecke](docs/images/mitmach-rennen.gif)

Im Ordner [`mini-rennbahn`](mini-rennbahn) steckt eine kleine, eigenständige Rennbahn in Python. Ihr trainiert darauf in wenigen Minuten eine eigene KI, ganz ohne Grafikkarte, und schaut danach zu, wie drei Lernstände gegeneinander fahren. Im Bild oben fliegt die KI nach 20.000 Trainingsschritten (orange) in einer Minute 7-mal ab, das fertige Modell (rot) gar nicht. Das Prinzip ist dasselbe wie beim Ghost, nur stark vereinfacht.

Kurz zusammengefasst, Details und Befehle für macOS und Linux stehen in der [Anleitung](mini-rennbahn/README.md):

```
cd laneshift-demo\mini-rennbahn
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python train.py
python drive.py
```

Die Mini-Rennbahn wird noch weiterentwickelt. Darstellung und Bedienung können sich also noch ändern.

## Lizenzen

- **LANESHIFT Demo** (Release-Downloads): kostenlos für den privaten Gebrauch, alle Rechte vorbehalten. Details in [`LICENSE-DEMO.md`](LICENSE-DEMO.md).
- **Mini-Rennbahn** (Ordner `mini-rennbahn`): MIT-Lizenz, siehe [`mini-rennbahn/LICENSE`](mini-rennbahn/LICENSE).

Carrera ist eine Marke der Carrera Toys GmbH, Audi und R8 sind Marken der AUDI AG. LANESHIFT steht in keiner Verbindung zu diesen Unternehmen.
