# Harte Sicherheitsgrenze für Kühlstellen

*Vorlage für Betreiber und Fachbetrieb. Kühl-Check by Rubyn AI*

## Warum Software allein nicht reicht

Kältesteuerungen haben eigene Grenzwerte wie maximale Abtauzeit oder Übertemperatur-Alarm. Diese Werte stehen aber **in derselben Steuerung, die ein Angreifer übernimmt**, und lassen sich über die gleiche Web-Oberfläche ändern. Bei den Angriffen im Herbst 2026 wurde laut Berichten genau das ausgenutzt: Die Steuerung bekam per Fernzugriff „Abtauen“ befohlen und hat gehorcht.

Eine **harte Sicherheitsgrenze** sitzt dagegen *neben* der Steuerung, im Stromkreis der Heizung, und hängt an keinem Netz.

## Prinzip

```
  Steuerung (Abtau-Ausgang) ──► [Zeitrelais max. t] ──► [Sicherheitsthermostat, Öffner] ──► Schütz Abtauheizung
                                                              ▲
                                                eigener Raumfühler (nicht der Reglerfühler)
```

| Baustein | Aufgabe | Richtwert |
|---|---|---|
| **Sicherheitsthermostat** je Kühlstelle (Hutschiene, eigener Fühler) | trennt die Abtauheizung, wenn der Raum zu warm wird; fail-safe: Fühlerbruch = Heizung aus; Rückstellung nur vor Ort | Plus-Kühlung 12 °C · Tiefkühlung −10 °C |
| **Abtau-Zeitrelais** | beendet jede Abtauung nach einer festen Zeit, auch wenn die Steuerung „weiter“ sagt | Herstellerwert + 10 % |
| **Meldekontakt** | meldet das Auslösen an einen unabhängigen Alarm (SMS/App) | – |

Ergebnis: Selbst wenn ein Angreifer die Steuerung vollständig übernimmt, kann er die Heizung nicht dauerhaft einschalten. Der Raum bleibt im sicheren Bereich, und Sie werden alarmiert.

## Wichtige Hinweise

- Planung und Einbau **nur durch einen Elektro- bzw. Kältefachbetrieb** (u. a. DIN EN 378, VDE 0100/0113, Herstellervorgaben, Gewährleistung).
- Richtwerte sind Vorschläge und müssen zur Anlage, zur Ware (z. B. GDP 2–8 °C bei Arzneimitteln) und zur Abtauart passen.
- Auch Verdichter-Sollwerte lassen sich manipulieren. Für besonders sensible Ware (Arzneimittel, Blutprodukte) zusätzlich einen **unabhängigen Temperaturschreiber mit Alarm** vorsehen.
- Einen fertigen **Brief an den Fachbetrieb** erzeugt Kühl-Check automatisch im Bericht.

## Dazu immer

1. Portfreigaben zur Steuerung im Router löschen, UPnP aus.
2. Standard-Passwörter ändern.
3. Fernwartung nur noch per VPN.
