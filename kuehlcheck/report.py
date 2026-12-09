"""Bericht als eigenständige HTML-Datei (druckbar): Ampel, Befunde, Maßnahmenplan,
Notfallkarte für den Schaltschrank und Brief an den Fachbetrieb (Sicherheitsgrenze)."""
from __future__ import annotations

import datetime as _dt
from html import escape as e

from . import VERSION
from .assess import MEASURES, SEV_LABEL, is_vpn_mapping
from .signatures import PORTS

T = {
    "title": ("Kühl-Check – Sicherheitsbericht", "Cooling Check – Security Report"),
    "for": ("Betrieb", "Business"),
    "date": ("Erstellt", "Created"),
    "ampel": {"rot": ("ROT – sofort handeln", "RED – act now"), "gelb": ("GELB – Lücken schließen", "YELLOW – close the gaps"),
              "gruen": ("GRÜN – gut aufgestellt", "GREEN – well protected")},
    "ampel_sub": {"rot": ("Ihre Kühlung kann so von außen manipuliert werden, wie bei den Angriffen auf Supermärkte im Herbst 2026 berichtet.",
                          "Your refrigeration can be manipulated from outside in the way reported for the supermarket attacks in autumn 2026."),
                  "gelb": ("Kein direkter Zugang von außen gefunden – aber es fehlen Schutzschichten, falls doch jemand hineinkommt.",
                           "No direct access from outside found – but protective layers are missing in case someone gets in."),
                  "gruen": ("Keine kritischen Lücken gefunden. Prüfen Sie nach jeder Änderung an Router oder Anlage erneut.",
                            "No critical gaps found. Check again after any change to the router or system.")},
    "loss": ("Was in einer Nacht verderben kann (grobe Schätzung)", "What could spoil in one night (rough estimate)"),
    "loss_note": ("Annahme: Angriff um 2 Uhr nachts, Anlage heizt im Abtau-Modus. Mit harter Sicherheitsgrenze bleibt fast alles erhalten.",
                  "Assumption: attack at 2 a.m., system heats in defrost mode. With a hard safety limit almost everything survives."),
    "findings": ("Befunde", "Findings"),
    "nofind": ("Keine Befunde.", "No findings."),
    "measures": ("Ihr Maßnahmenplan – in dieser Reihenfolge", "Your action plan – in this order"),
    "cost": ("Kosten", "Cost"), "who": ("Wer / Aufwand", "Who / effort"), "done": ("erledigt", "done"),
    "devices": ("Geräte im lokalen Netz", "Devices on the local network"),
    "net": ("Geprüftes Netz", "Network checked"), "hosts": ("Adressen", "addresses"),
    "nodev": ("Kein Netz-Check durchgeführt.", "No network check performed."),
    "router": ("Portfreigaben im Router (UPnP)", "Router port forwardings (UPnP)"),
    "inet": ("Sicht aus dem Internet", "View from the internet"),
    "card": ("NOTFALLKARTE KÜHLUNG – an den Schaltschrank hängen", "COOLING EMERGENCY CARD – hang on the control cabinet"),
    "letter": ("Brief an Ihren Kälte-/Elektrofachbetrieb", "Letter to your refrigeration/electrical contractor"),
    "print": ("Drucken / als PDF speichern", "Print / save as PDF"),
    "foot": ("Erstellt mit Kühl-Check by Rubyn AI – kostenlos, lokal, ohne Abo. Ergebnis ohne Gewähr; ersetzt keine Prüfung durch einen Fachbetrieb.",
             "Created with Cooling Check by Rubyn AI – free, local, no subscription. No warranty; does not replace an inspection by a qualified contractor."),
}

CARD = {
    "de": [
        ("Alarm: Kühlung zu warm / Anlage taut nachts ab / Werte „spielen verrückt“", ""),
        ("1. Netzwerkkabel der Kältesteuerung ziehen", "Damit kann niemand mehr von außen eingreifen. Kühlung läuft lokal weiter."),
        ("2. Regler am Schaltschrank auf „Lokal / Hand“", "Abtauung beenden, Sollwert lokal setzen (Plus-Kühlung 5 °C, TK −20 °C)."),
        ("3. Kälte-Notdienst anrufen", "Nummer: ______________________"),
        ("4. Ware sichern", "Türen zu lassen. Temperatur notieren (Uhrzeit + Wert) – wichtig für Versicherung und Ware-Freigabe."),
        ("5. Erst nach Prüfung wieder ans Netz", "Passwort ändern, Portfreigabe im Router löschen."),
    ],
    "en": [
        ("Alarm: cooling too warm / system defrosting at night / values 'going crazy'", ""),
        ("1. Unplug the controller's network cable", "Nobody can interfere from outside any more. Cooling continues locally."),
        ("2. Switch the controller to 'Local / Manual'", "Stop the defrost, set the setpoint locally (chilled 5 °C, frozen −20 °C)."),
        ("3. Call the refrigeration emergency service", "Number: ______________________"),
        ("4. Protect the goods", "Keep doors closed. Write down temperature (time + value) – needed for insurance and release of goods."),
        ("5. Reconnect only after a check", "Change password, delete router port forwarding."),
    ],
}

LETTER = {
    "de": """<p>Sehr geehrte Damen und Herren,</p>
<p>nach den Angriffen auf Kälteanlagen im Herbst 2026 (Fernzugriff auf Kältesteuerungen, nächtlich erzwungener Abtau-Modus,
Raumtemperaturen bis ca. 50 °C) möchten wir unsere Anlage mit einer <b>netzunabhängigen Sicherheitsgrenze</b> nachrüsten.
Bitte erstellen Sie uns ein Angebot für folgende Punkte, gemäß den einschlägigen Normen (u. a. DIN EN 378, VDE 0100/0113):</p>
<ol>
<li><b>Sicherheitsthermostat je Kühlstelle</b> (eigener Fühler, nicht über die Regelung): öffnet bei Überschreiten eines Grenzwertes
(Vorschlag: Plus-Kühlung 12 °C, Tiefkühlung −10 °C) den Steuerstromkreis der <b>Abtauheizung</b>. Kontakt als Öffner, fail-safe
(Fühlerbruch = Heizung aus). Rückstellung nur vor Ort.</li>
<li><b>Abtau-Zeitbegrenzung in Hardware</b>: Zeitrelais im Heizungs-Steuerkreis, das jede Abtauung unabhängig vom Regler
nach max. ___ Minuten (Vorschlag: Herstellerwert + 10 %) beendet.</li>
<li><b>Meldekontakt</b> des Sicherheitsthermostats auf einen unabhängigen Alarmgeber (SMS/App).</li>
<li>Prüfung, ob <b>Portfreigaben/Cloud-Zugänge</b> zur Regelung bestehen; Fernzugriff künftig nur über VPN.</li>
<li>Änderung aller <b>Standard-Passwörter</b> der Regelung, Übergabe der neuen Zugangsdaten an uns.</li>
</ol>
<p>Ziel: Selbst ein manipulierter Fernbefehl („Abtauen“, „Heizen“, Sollwert +50 °C) darf die Ware physikalisch nicht gefährden.</p>
<p>Mit freundlichen Grüßen</p>
<p>______________________________ (Name, Betrieb, Datum)</p>""",
    "en": """<p>Dear Sir or Madam,</p>
<p>following the attacks on refrigeration systems in autumn 2026 (remote access to refrigeration controllers, defrost mode
forced at night, room temperatures up to approx. 50 °C) we would like to retrofit our system with a <b>network-independent
safety limit</b>. Please send us a quote for the following, in accordance with applicable standards (e.g. EN 378, IEC 60204):</p>
<ol>
<li><b>Safety thermostat per cold room</b> (own sensor, independent of the controller): opens the control circuit of the
<b>defrost heater</b> when a limit is exceeded (suggestion: chilled 12 °C, frozen −10 °C). Normally-closed contact, fail-safe
(sensor break = heater off). Reset on site only.</li>
<li><b>Hardware defrost time limit</b>: timer relay in the heater control circuit that ends every defrost after max. ___ minutes
(suggestion: manufacturer value + 10 %), independent of the controller.</li>
<li><b>Signal contact</b> of the safety thermostat to an independent alarm device (SMS/app).</li>
<li>Check for <b>port forwardings / cloud access</b> to the controller; remote access via VPN only in future.</li>
<li>Change all <b>default passwords</b> of the controller and hand the new credentials over to us.</li>
</ol>
<p>Goal: even a manipulated remote command ('defrost', 'heat', setpoint +50 °C) must not physically endanger the goods.</p>
<p>Kind regards</p>
<p>______________________________ (name, business, date)</p>""",
}

CSS = """
*{box-sizing:border-box} body{margin:0;font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#0f172a;background:#f1f5f9}
.wrap{max-width:900px;margin:0 auto;padding:28px 22px 60px} h1{font-size:26px;margin:0 0 4px} h2{font-size:19px;margin:34px 0 12px;padding-bottom:6px;border-bottom:2px solid #e2e8f0}
.meta{color:#64748b;font-size:13px} .box{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:18px 20px;margin:14px 0}
.ampel{display:flex;gap:20px;align-items:center} .lights{background:#0f172a;border-radius:16px;padding:10px;display:flex;flex-direction:column;gap:8px}
.lights i{width:34px;height:34px;border-radius:50%;background:#334155;display:block} .lights i.on.rot{background:#ef4444;box-shadow:0 0 18px #ef4444}
.lights i.on.gelb{background:#f59e0b;box-shadow:0 0 18px #f59e0b} .lights i.on.gruen{background:#22c55e;box-shadow:0 0 18px #22c55e}
.verdict{font-size:24px;font-weight:800} .verdict.rot{color:#b91c1c} .verdict.gelb{color:#b45309} .verdict.gruen{color:#15803d}
.loss{font-size:30px;font-weight:800;color:#0f172a} .small{font-size:13px;color:#64748b}
.f{display:flex;gap:12px;padding:10px 0;border-top:1px solid #f1f5f9} .f:first-child{border-top:0}
.tag{flex:none;font:700 11px system-ui;letter-spacing:.06em;padding:3px 8px;border-radius:6px;height:fit-content;min-width:78px;text-align:center}
.krit{background:#fee2e2;color:#991b1b} .hoch{background:#ffedd5;color:#9a3412} .mittel{background:#fef9c3;color:#854d0e} .info{background:#e0f2fe;color:#075985}
.f .d{font-size:13px;color:#64748b;margin-top:2px;word-break:break-word}
table{width:100%;border-collapse:collapse;font-size:14px} th,td{text-align:left;padding:7px 8px;border-bottom:1px solid #e2e8f0;vertical-align:top} th{font-size:12px;color:#64748b;text-transform:uppercase;letter-spacing:.05em}
.m{display:grid;grid-template-columns:28px 1fr 150px;gap:10px;padding:12px 0;border-top:1px solid #f1f5f9} .m:first-child{border-top:0}
.m .n{width:26px;height:26px;border-radius:50%;background:#0e7490;color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center;font-size:13px}
.m .c{font-size:13px;color:#334155} .m .c b{display:block;color:#0f172a}
.card{border:4px solid #dc2626;border-radius:14px;padding:18px 22px;background:#fff} .card h3{margin:0 0 10px;color:#dc2626;font-size:20px}
.card .s{padding:8px 0;border-top:1px dashed #fecaca} .card .s b{font-size:17px} .letter{background:#fff;border:1px solid #e2e8f0;padding:26px 30px;border-radius:6px}
.pb{page-break-before:always} .btn{display:inline-block;margin-top:10px;padding:8px 14px;background:#0e7490;color:#fff;border-radius:8px;text-decoration:none;font-weight:600;border:0;cursor:pointer;font-size:14px}
.chk{width:18px;height:18px;border:2px solid #94a3b8;border-radius:4px;display:inline-block;vertical-align:middle;margin-right:6px}
footer{margin-top:40px;font-size:12px;color:#94a3b8}
@media print{body{background:#fff}.noprint{display:none}.box{break-inside:avoid}.wrap{padding:0}}
"""


def build_report(result: dict, lang: str = "de", business: str = "", scan: dict | None = None,
                 router: dict | None = None, internet: dict | None = None) -> str:
    L = 0 if lang == "de" else 1
    t = lambda k: T[k][L]
    a = result["ampel"]
    now = _dt.datetime.now().strftime("%d.%m.%Y %H:%M" if L == 0 else "%Y-%m-%d %H:%M")
    out = [f"<!DOCTYPE html><html lang='{lang}'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
           f"<title>{e(t('title'))}</title><style>{CSS}</style></head><body><div class='wrap'>"]
    out.append(f"<h1>{e(t('title'))}</h1><div class='meta'>{e(t('for'))}: <b>{e(business or '—')}</b> · {e(t('date'))}: {now} · v{VERSION}</div>")
    out.append("<button class='btn noprint' onclick='window.print()'>🖨 " + e(t("print")) + "</button>")

    lights = "".join(f"<i class='{c}{' on' if c == a else ''}'></i>" for c in ("rot", "gelb", "gruen"))
    out.append(f"<div class='box ampel'><div class='lights'>{lights}</div><div><div class='verdict {a}'>{e(T['ampel'][a][L])}</div>"
               f"<div>{e(T['ampel_sub'][a][L])}</div></div></div>")

    if result.get("goods_value_eur"):
        fmt = f"{result['loss_eur']:,.0f} €".replace(",", "." if L == 0 else ",")
        out.append(f"<div class='box'><div class='small'>{e(t('loss'))}</div><div class='loss'>{fmt}</div>"
                   f"<div class='small'>{e(t('loss_note'))}</div></div>")

    out.append(f"<h2>{e(t('findings'))}</h2><div class='box'>")
    if not result["findings"]:
        out.append(f"<div>{e(t('nofind'))}</div>")
    for f in result["findings"]:
        out.append(f"<div class='f'><span class='tag {f['sev']}'>{SEV_LABEL[f['sev']][L]}</span><div>{e(f[lang])}"
                   + (f"<div class='d'>{e(f['detail'])}</div>" if f.get("detail") else "") + "</div></div>")
    out.append("</div>")

    out.append(f"<h2>{e(t('measures'))}</h2><div class='box'>")
    for i, m in enumerate(result["measures"], 1):
        M = MEASURES[m]
        out.append(f"<div class='m'><span class='n'>{i}</span><div><span class='chk'></span>{e(M[lang])}</div>"
                   f"<div class='c'><b>{e(M['cost'])}</b>{e(M['who'][L])}</div></div>")
    out.append("</div>")

    out.append(f"<h2>{e(t('devices'))}</h2><div class='box'>")
    if scan:
        out.append(f"<div class='small'>{e(t('net'))}: {e(scan['network'])} · {scan['hosts_checked']} {e(t('hosts'))}</div>")
        if scan["devices"]:
            out.append("<table><tr><th>IP</th><th>" + ("Gerät" if L == 0 else "Device") + "</th><th>Ports</th></tr>")
            for d in scan["devices"]:
                name = f"<b>{e(d['vendor'])}</b> – {e(d['product'])}" if d["is_controller"] else e(d["title"] or d["server"] or "—")
                ports = ", ".join(f"{p} {PORTS.get(p, ('',))[0]}" for p in d["ports"])
                out.append(f"<tr><td>{e(d['ip'])}</td><td>{'❄️ ' if d['is_controller'] else ''}{name}</td><td>{e(ports)}</td></tr>")
            out.append("</table>")
    else:
        out.append(f"<div>{e(t('nodev'))}</div>")
    out.append("</div>")

    if router is not None:
        out.append(f"<h2>{e(t('router'))}</h2><div class='box'>")
        if router.get("error"):
            out.append(f"<div class='small'>{e(router['error'])}</div>")
        if router.get("mappings"):
            out.append("<table><tr><th>Extern</th><th>→ Intern</th><th>" + ("Beschreibung" if L == 0 else "Description") + "</th></tr>")
            vpn = [m for m in router["mappings"] if is_vpn_mapping(m)]
            for m in [m for m in router["mappings"] if not is_vpn_mapping(m)]:
                out.append(f"<tr><td>{m['external_port']}/{e(m['protocol'])}</td><td>{e(m['internal_ip'])}:{m['internal_port']}</td><td>{e(m['description'])}</td></tr>")
            if vpn:
                names = ", ".join(sorted({m["description"] for m in vpn}))
                txt = (f"{len(vpn)} automatische VPN-Freigaben ({names}) – gewollt, unbedenklich" if L == 0
                       else f"{len(vpn)} automatic VPN forwardings ({names}) – intended, harmless")
                out.append(f"<tr><td colspan='3' class='small'>✓ {e(txt)}</td></tr>")
            out.append("</table>")
        elif not router.get("error"):
            out.append("<div>" + ("Keine Portfreigaben gefunden. 👍" if L == 0 else "No port forwardings found. 👍") + "</div>")
        out.append("</div>")

    if internet is not None:
        out.append(f"<h2>{e(t('inet'))}</h2><div class='box'>")
        if internet.get("error"):
            out.append(f"<div class='small'>{e(internet['error'])}</div>")
        else:
            ports = ", ".join(map(str, internet["ports"])) or ("keine bekannt 👍" if L == 0 else "none known 👍")
            out.append(f"<div>IP {e(internet['public_ip'])} – " + ("offene Ports" if L == 0 else "open ports") + f": <b>{e(ports)}</b></div>")
        out.append("</div>")

    out.append(f"<h2 class='pb'>{e(t('card'))}</h2><div class='card'><h3>❄️ {e(CARD[lang][0][0])}</h3>")
    for head, txt in CARD[lang][1:]:
        out.append(f"<div class='s'><b>{e(head)}</b><div>{e(txt)}</div></div>")
    out.append("</div>")

    out.append(f"<h2 class='pb'>{e(t('letter'))}</h2><div class='letter'>{LETTER[lang]}</div>")
    out.append(f"<footer>{e(t('foot'))}</footer></div></body></html>")
    return "".join(out)
