# Mini-Rennbahn: eine KI lernt Autorennbahn fahren

![Drei Lernstände der KI auf der Übungsstrecke](../docs/images/mitmach-rennen.gif)

Eine kleine Autorennbahn zum Selbst-Trainieren, von oben gesehen. Ihr trainiert eine KI per Reinforcement Learning und schaut danach zu, wie drei Lernstände gegeneinander fahren: nach 20.000 Trainingsschritten (orange), nach 80.000 Schritten (blau) und fertig trainiert (rot). Jedes Kreuz ist ein Abflug.

Das Training dauert auf einem normalen PC wenige Minuten. Eine Grafikkarte ist nicht nötig.

> Die Mini-Rennbahn wird noch weiterentwickelt. Darstellung und Bedienung können sich also noch ändern.

## So funktioniert es

Ein Auto fährt auf einem Rundkurs. 20-mal pro Sekunde entscheidet die KI, wie schnell es fahren soll. Ist es in einer Kurve zu schnell, fliegt es ab und steht eine Sekunde. Das Prinzip ist dasselbe wie beim Ghost in LANESHIFT, nur stark vereinfacht.

| | |
|---|---|
| **Was die KI sieht** | ihr eigenes Tempo und wie stark die Strecke an fünf Punkten vor ihr gekrümmt ist (direkt unter dem Auto sowie 0,3, 0,6, 1,2 und 2 m voraus) |
| **Was die KI tut** | ein Zieltempo wählen, eine von neun Stufen zwischen 0 und 4 m/s |
| **Was die KI bekommt** | einen Punkt pro gefahrenem Meter und 5 Punkte Abzug für jeden Abflug |

Mehr Tempo bringt also mehr Punkte, aber jeder Abflug kostet. Wie schnell eine Kurve geht, sagt der KI niemand. Das findet sie durch Ausprobieren selbst heraus.

| Datei | Inhalt |
|---|---|
| `mini_track_env.py` | die Rennbahn als Gymnasium-Umgebung: Strecken, Fahrphysik, Belohnung |
| `train.py` | trainiert die KI mit PPO aus Stable-Baselines3 |
| `drive.py` | lässt die Lernstände gegeneinander fahren und zeigt das Rennen an |
| `test_env.py` | Selbsttest der Umgebung ohne Training |

## Installation

Ihr braucht Python 3.10 oder neuer.

**1. Repo herunterladen**, entweder mit Git:

```
git clone https://github.com/fabiveloper/laneshift-demo.git
```

oder auf der Repo-Seite über „Code“ und „Download ZIP“. Der entpackte Ordner heißt dann `laneshift-demo-main`, die Befehle unten gelten entsprechend.

**2. Virtuelle Umgebung anlegen und Pakete installieren.** Alles landet in einer virtuellen Umgebung (venv), damit nichts auf eurem System durcheinanderkommt.

Windows (PowerShell):

```
cd laneshift-demo\mini-rennbahn
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS und Linux (Terminal):

```
cd laneshift-demo/mini-rennbahn
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Unter Linux lädt pip standardmäßig die große PyTorch-Version mit Grafikkarten-Unterstützung. Wer nur die CPU nutzt, installiert vorher die schlanke Variante: `pip install torch --index-url https://download.pytorch.org/whl/cpu`

## Ausprobieren

Alle Befehle laufen im Ordner `mini-rennbahn` mit aktiver venv.

1. **Selbsttest** ohne Training. Prüft die Strecken und vergleicht einen vorsichtigen Fahrer mit Vollgas:
   ```
   python test_env.py
   ```
2. **Trainieren** (300.000 Schritte, auf einem normalen PC wenige Minuten). Alle 20.000 Schritte zeigt eine Zeile, wie viele Runden und Abflüge die KI gerade pro Fahrt schafft. Ihr seht also live, wie sie lernt:
   ```
   python train.py
   ```
3. **Zuschauen:** Ein Fenster zeigt die Strecke von oben. Darauf fahren gleichzeitig drei Autos gegeneinander: die KI nach 20.000 Schritten, nach 80.000 Schritten und fertig trainiert. Rechts stehen live Runden, Abflüge und Tempo. Jeder Abflug hinterlässt ein Kreuz in der Farbe des Autos, so seht ihr genau, in welcher Kurve es passiert:
   ```
   python drive.py
   ```
4. **Unbekannte Strecke:** Die Teststrecke mit Haarnadel und S-Kurve hat die KI im Training nie gesehen. Mit `--vollgas` fährt zum Vergleich ein Auto mit, das nie bremst:
   ```
   python drive.py --track test --vollgas
   ```
5. **Als GIF speichern** statt im Fenster anzeigen, zum Beispiel zum Teilen:
   ```
   python drive.py --track test --vollgas --gif rennen.gif
   ```

Ein Rennen dauert 60 Sekunden und läuft doppelt so schnell ab, ihr schaut also 30 Sekunden zu. Mit `--sekunden 120` wird länger gefahren, mit `--zeitraffer 1` läuft alles in Echtzeit, mit `--nur-fertig` fährt nur das fertige Modell. Nach dem Rennen steht die Endabrechnung zusätzlich in der Konsole.

Die Zwischenstände fahren so, wie die KI zu diesem Zeitpunkt im Training gefahren ist: Sie probiert noch aus und wählt ihr Tempo teilweise zufällig. Das fertige Modell nimmt immer seine beste Wahl.

Alles, was zu einem Training gehört, landet in einem eigenen Ordner unter `ergebnisse`:

```
ergebnisse/
└── modell/
    ├── modell.zip          das fertig trainierte Netz
    ├── stufe_020k.zip      Zwischenstand nach 20.000 Schritten
    ├── stufe_080k.zip      Zwischenstand nach 80.000 Schritten
    ├── einstellungen.json  womit trainiert wurde (drive.py liest das selbst)
    ├── logs/               Runden, Abflüge und Belohnung jeder Trainingsfahrt
    ├── lernkurve.png       Belohnung und Abflüge über das Training
    └── rennen.gif          falls mit --gif gespeichert
```

Mit `--name` gebt ihr einem Training einen eigenen Namen und damit einen eigenen Ordner, zum Beispiel `python train.py --name kurzsichtig --radar kurz` und danach `python drive.py --name kurzsichtig`. Die Lernkurve eines fertigen Trainings lässt sich mit `python train.py --name modell --plot-only` neu zeichnen.

## Was ihr sehen solltet

In unserem Testlauf dauerte das Training 2 Minuten 37 Sekunden. Nach 20.000 Schritten flog die KI noch gut 11-mal pro Fahrt ab, nach 40.000 Schritten nur noch knapp 3-mal. Am Ende fuhr sie rund 6 Runden pro Minute. Auf der Übungsstrecke fährt das fertige Modell ohne Abflug. Eure Zahlen weichen etwas ab, weil jedes Training mit anderen Zufallszahlen startet.

Spannend wird es auf der Teststrecke. Dort fliegt auch das fertige Modell ein paar Mal ab, und die Kreuze zeigen genau, in welchen Kurven. So enge Kurvenfolgen gab es auf der Übungsstrecke nicht. Die KI hat also gelernt, vor Kurven zu bremsen, sich dabei aber auch auf ihre eine Trainingsstrecke eingestellt. Wer das beheben will, findet unten einen Ansatz.

## Wenn etwas hakt

- **PowerShell meldet, dass `Activate.ps1` nicht ausgeführt werden darf:** einmal `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` ausführen, mit „J“ bestätigen und die venv erneut aktivieren.
- **Windows findet `python` nicht oder öffnet den Microsoft Store:** Python von python.org installieren und dabei „Add python.exe to PATH“ anhaken, oder statt `python` den Befehl `py` verwenden.
- **`drive.py` öffnet kein Fenster** (etwa per SSH oder in WSL): mit `--gif rennen.gif` speichern und das GIF ansehen.
- **`drive.py` findet kein Modell:** zuerst `python train.py` ausführen. Bei eigenem Namen gehört derselbe `--name` auch an `drive.py`.

## Ideen zum Weiterbauen

- Eigene Strecken in `TRACKS` in `mini_track_env.py` anlegen. Eine Strecke ist eine Liste von Punkten in Metern, durch die eine glatte, geschlossene Linie gelegt wird. `python test_env.py` prüft, ob die Kurven nicht zu eng sind.
- Die Haftung `GRIP` oder die Abflugstrafe `CRASH_PENALTY` ändern und beobachten, wie sich der Fahrstil verändert.
- Mit `--radar kurz` sieht die KI nur noch 30 cm weit. Fährt sie dann vorsichtiger oder fliegt sie öfter ab?
- Mit `--position` verrät die Umgebung der KI zusätzlich, wo auf der Runde sie gerade ist. Lernt sie die Strecke dann auswendig und fährt auf der Teststrecke schlechter?
- Abwechselnd auf mehreren Strecken trainieren, damit die KI besser auf unbekannten Strecken fährt. Dazu legt ihr eine weitere Strecke in `TRACKS` an und lasst `MiniTrackEnv` bei jedem `reset` zufällig eine davon wählen. Die Teststrecke bleibt dabei tabu, sonst ist der Test nichts mehr wert.

## Lizenz

Der Code in diesem Ordner steht unter der MIT-Lizenz (siehe `LICENSE`). Ihr dürft ihn verwenden, ändern und weitergeben.
