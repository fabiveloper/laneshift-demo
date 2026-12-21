# LANESHIFT Demo

LANESHIFT ist eine Autorennbahn-Simulation in Unity mit einem KI-Gegner, dem Ghost. Der Ghost hat per Reinforcement Learning selbst fahren gelernt und fährt auch auf Strecken, die er nie gesehen hat. Vorbild ist eine Carrera-Digital-132-Bahn.

## Download

Die Demo gibt es kostenlos für Windows, macOS und Linux unter **[Releases](../../releases/latest)**.

**Inhalt der Demo:**
- Die Standardstrecke, nachgebaut nach einer echten Carrera-Digital-132-Bahn
- Freies Fahren gegen den Ghost, Speed- und Brakelevel von 1 bis 10
- Bis zu 3 Autos: du und 2 KIs oder 3 KIs
- Handy als Controller im selben WLAN (1 Handy)
- Welt: Hobbyraum

Rennmodus, weitere Strecken und Welten, der Nachtmodus sowie Mehrspieler mit mehreren Handys gibt es nur in der Vollversion.

## Starten

1. Passende ZIP-Datei aus den Releases herunterladen und entpacken.
2. Starten:
   - **Windows:** `LANESHIFT.exe` doppelklicken. Erscheint eine SmartScreen-Warnung: „Weitere Informationen“, dann „Trotzdem ausführen“.
   - **macOS:** Die App ist nicht signiert. Beim ersten Start mit Rechtsklick auf die App „Öffnen“ wählen und bestätigen. Meldet das Spiel danach, dass es die Konfiguration nicht lesen darf, im Terminal einmal `xattr -cr LANESHIFT.app` im entpackten Ordner ausführen.
   - **Linux:** Im Terminal einmal `chmod +x LANESHIFT.x86_64` ausführen, danach starten.

Der Ordner `Config` muss neben `LANESHIFT.exe`, `LANESHIFT.app` bzw. `LANESHIFT.x86_64` liegen bleiben, darin stehen Einstellungen und Strecken.

## Steuerung

**Handy als Controller:** Handy und PC ins selbe WLAN, im Spiel den Mehrspieler-Bildschirm öffnen und den QR-Code mit dem Handy scannen.

## Selbst eine KI trainieren

Im Ordner [`mini-rennbahn`](mini-rennbahn) steckt eine kleine, eigenständige Rennbahn zum Selbst-Trainieren mit Python, Gymnasium und Stable-Baselines3. Sie zeigt das Prinzip hinter dem Ghost im Kleinen und läuft auf jedem normalen PC in wenigen Minuten.

## Lizenzen

- **LANESHIFT Demo** (Release-Downloads): kostenlos für den privaten Gebrauch, alle Rechte vorbehalten. Details in [`LICENSE-DEMO.md`](LICENSE-DEMO.md).
- **Mini-Rennbahn** (Ordner `mini-rennbahn`): MIT-Lizenz, siehe [`mini-rennbahn/LICENSE`](mini-rennbahn/LICENSE).

Carrera ist eine Marke der Carrera Toys GmbH, Audi und R8 sind Marken der AUDI AG. LANESHIFT ist ein privates Projekt und steht in keiner Verbindung zu diesen Unternehmen.
