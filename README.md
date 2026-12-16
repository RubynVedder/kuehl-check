# Kühl-Check by Rubyn AI

🇬🇧 [English version](README.en.md)

**Kostenloser Sicherheits-Check für Kühl- und Kälteanlagen, gedacht für kleine Märkte, Bäckereien, Metzgereien, Apotheken, Gastronomie und alle, die sich kein Sicherheits-Abo leisten können.**
Läuft komplett auf dem eigenen Computer, ohne Konto, ohne Cloud und ohne Installation von Zusatzpaketen.

![Kühl-Check – Startseite](docs/start.png)

⬇️ **Download:** https://github.com/RubynVedder/kuehl-check/releases/latest (Windows: `Kuehl-Check.exe` · Linux/Mac: ZIP)
🎬 **Erklärvideo (DE/EN):** [https://youtu.be/x_zliMrN9CY](https://youtu.be/x_zliMrN9CY)

[![Kühl-Check Erklärvideo](docs/thumb.png)](https://youtu.be/x_zliMrN9CY)

🔧 **Anleitung „Harte Sicherheitsgrenze“ für den Fachbetrieb:** [docs/sicherheitsgrenze.md](docs/sicherheitsgrenze.md)

## Welches Problem es löst

Im Herbst 2026 wurden laut Medienberichten Kälteanlagen in Supermärkten, bei Blutbanken und bei einem Pharma-Händler in mehreren europäischen Ländern **nachts per Fernzugriff in den Abtau-Modus geschaltet**. Die Kühlung lief nicht mehr, die Räume heizten sich auf, und tonnenweise Ware verdarb. Möglich war das, weil die Webserver der Kältesteuerungen **offen im Internet** hingen, oft noch mit **Standard-Passwort**. Nach Angaben der Bundesregierung hätte das „jedermann“ ausführen können.

Große Ketten haben dafür eine IT-Abteilung. Ein kleiner Markt hat einen Kälte-Monteur, einen Router und viel Ware in der Kühlung. Für diese Betriebe ist Kühl-Check gemacht.

## Drei Schutzschichten

| Schicht | Was | Kosten |
|---|---|---|
| **1 · Nicht erreichbar** | Kühl-Check findet Kältesteuerungen im eigenen Netz und Portfreigaben im Router. Danach: Freigabe löschen, Passwort ändern. | 0 € |
| **2 · Früh bemerken** | Unabhängiger Temperatur-Alarm aufs Handy, Notfallkarte am Schaltschrank | ca. 30–80 € |
| **3 · Harte Grenze** | Sicherheitsthermostat und Abtau-Zeitrelais **in Hardware**. Ein Fernbefehl „Heizen“ läuft ins Leere, weil diese Teile an keinem Netz hängen und sich nicht hacken lassen. | ca. 50–250 € inkl. Einbau |

Schicht 1 schließt die Tür, durch die der Angriff kam. Schicht 3 begrenzt den Schaden durch einen Fernbefehl „Abtauen/Heizen“: Die Heizung wird hart abgeschaltet. Gegen einen Angriff, der die Kühlung einfach **ausschaltet**, hilft sie nicht – dafür ist Schicht 2 (unabhängiger Alarm + jemand, der nachts kommt) da.

## Was Kühl-Check macht

1. **Sechs kurze Fragen**: Wie kommt der Monteur von außen an die Anlage? Ist das Werks-Passwort noch aktiv? Gibt es einen Alarm und eine Sicherheitsgrenze?
2. **Netz-Check (nur lesend)**: Kühl-Check sucht im lokalen Netz nach Kältesteuerungen (u. a. Danfoss, Copeland/Dixell, Carel, Eliwell, Wurm) und nach riskanten Diensten wie Telnet, FTP, Modbus oder VNC.
3. **Router fragen**: Er liest über UPnP aus, welche Geräte per Portfreigabe aus dem Internet erreichbar sind. Das ist genau das Muster der Angriffe. **Grenze:** UPnP zeigt nur Freigaben, die Geräte selbst angelegt haben. Von Hand im Router eingerichtete Freigaben (typisch für Monteur-Fernwartung) sind so nicht sichtbar – der Bericht erinnert daran, diese im Router-Menü zu prüfen.
4. **Optional die Sicht aus dem Internet**: Kühl-Check fragt nach, welche Ports Ihres Anschlusses öffentlich bekannt offen sind (über ipify und Shodan InternetDB, kostenlos, nur mit Ihrer Zustimmung).
5. **Bericht zum Ausdrucken** mit diesen Teilen:
   - Ampel und Schätzung, was in einer Nacht verderben könnte
   - Befunde und **Maßnahmenplan mit Kosten**
   - **Notfallkarte** für den Schaltschrank
   - **fertiger Brief an den Kälte-/Elektrofachbetrieb** für die Sicherheitsgrenze

![Bericht](docs/bericht.png)

## Grenzen (offen benannt)

- **Router-Freigaben:** Über UPnP sieht Kühl-Check nur Freigaben, die Geräte selbst angelegt haben. Von Hand eingerichtete Freigaben (der häufigste Weg für Monteur-Fernwartung) sind unsichtbar – der Bericht erinnert daran, sie im Router-Menü zu prüfen.
- **Geräte-Erkennung:** Eine Kältesteuerung wird nur erkannt, wenn sie eine Web-Oberfläche mit Herstellerhinweis zeigt (Startseite, Titel, Server-Kopfzeile). Steuerungen ohne Web-Oberfläche, hinter Gateways oder in anderen Netzsegmenten/VLANs werden nicht gefunden. „Keine Steuerung gefunden“ heißt nicht „keine vorhanden“.
- **Port-Liste:** Geprüft werden 13 typische Ports, kein vollständiger Port-Scan.
- **Internet-Sicht:** Shodan InternetDB ist ein Momentbild aus der Vergangenheit, kein Live-Test von außen. Hinter Carrier-Grade-NAT (viele Mobilfunk-/Glasfaseranschlüsse) zeigt sie nicht Ihren Anschluss.
- **Fragebogen:** Die Ampel stützt sich zu einem großen Teil auf Ihre Antworten. Falsche oder geschätzte Antworten ergeben eine falsche Ampel.
- **Schadensschätzung:** bewusst grob (fester Anteil 5–100 % des Warenwerts je nach Alarm/Sicherheitsgrenze), keine Kälte- oder Temperaturberechnung.
- **Grünes Ergebnis** heißt: nichts Auffälliges gefunden – keine Bestätigung, dass die Anlage sicher ist.

**Was Kühl-Check nicht tut:** Er meldet sich nirgends an, probiert keine Passwörter aus und verändert nichts an Geräten oder Router. Öffentliche Internet-Adressen lehnt er grundsätzlich ab, geprüft wird nur das eigene Netz.

## Installation & Start

**Windows:** `Kuehl-Check.exe` aus dem [Release](https://github.com/RubynVedder/kuehl-check/releases/latest) laden und doppelklicken. Der Browser öffnet sich von selbst.

**Linux / Mac / Windows mit Python (3.9 oder neuer):** ZIP entpacken, dann:

```bash
./start.sh            # Linux/Mac   (Windows: start.bat doppelklicken)
```

**Erst ausprobieren, ohne das eigene Netz:** Diese Variante startet ein simuliertes Laden-Netz mit drei Kältesteuerungen, einem Drucker, einer Kasse und einem Router mit Portfreigabe:

```bash
python run.py --demo
```

**Ohne Oberfläche (für Techniker):**

```bash
python run.py --cli --netz 192.168.178.0/24 --antworten antworten.json --warenwert 40000 --out bericht.html
python selftest.py    # Selbsttest
```

Die Berichte landen im Ordner `Kuehl-Check-Berichte` im Benutzerverzeichnis.

## Aufbau

```
kuehlcheck/netscan.py     Netz-Check (nur lokale Adressen, nur lesend)
kuehlcheck/signatures.py  Erkennungsmerkmale von Kältesteuerungen
kuehlcheck/upnp.py        Portfreigaben im Router auslesen
kuehlcheck/exposure.py    Sicht aus dem Internet (freiwillig)
kuehlcheck/assess.py      Fragebogen, Ampel, Maßnahmenplan
kuehlcheck/report.py      Bericht, Notfallkarte, Brief an den Fachbetrieb
kuehlcheck/webui.py       Oberfläche im Browser (nur 127.0.0.1)
demo/mock_markt.py        simuliertes Laden-Netz für Demo und Tests
```

Python-Standardbibliothek, keine Abhängigkeiten.

## Hinweis / Disclaimer

Kühl-Check gibt eine Ersteinschätzung und ersetzt keine Prüfung durch einen Fachbetrieb. Arbeiten an der Kälte- und Elektroanlage gehören in die Hände eines Fachbetriebs. Nutzen Sie den Netz-Check nur in Netzen, für die Sie verantwortlich sind. Herstellernamen dienen nur der Geräte-Erkennung; es besteht keine Verbindung zu diesen Herstellern.

Verwandt: [KRITIS-CRS](https://github.com/RubynVedder/kritis-crs) simuliert, wie sich solche Ausfälle in kritischer Infrastruktur fortpflanzen.

Lizenz: MIT

Ideen, Konzeptionen und Umsetzungen in Zusammenarbeit mit Richel Vedder.
