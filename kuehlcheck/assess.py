"""Bewertung: Fragebogen + Netz-Befunde → Ampel, Befunde, Maßnahmenplan, Schadensschätzung."""
from __future__ import annotations

from .signatures import PORTS, RISKY_PORTS

# ---------------------------------------------------------------- Fragebogen
QUESTIONS = [
    {"id": "remote", "de": "Wie kommt der Kälte-Monteur von außen an die Anlage?",
     "en": "How does the refrigeration technician access the system remotely?",
     "options": [
         ("none", "Gar nicht – nur vor Ort", "Not at all – on site only"),
         ("vpn", "Über VPN / gesicherten Fernzugang", "Via VPN / secured remote access"),
         ("cloud", "Über das Portal des Herstellers", "Via the manufacturer's cloud portal"),
         ("portforward", "Über eine Portfreigabe im Router / direkte Adresse", "Via router port forwarding / direct address"),
         ("unknown", "Weiß ich nicht", "I don't know")]},
    {"id": "password", "de": "Wurde das Werks-Passwort der Kältesteuerung geändert?",
     "en": "Has the factory password of the refrigeration controller been changed?",
     "options": [("yes", "Ja, eigenes starkes Passwort", "Yes, own strong password"),
                 ("no", "Nein / Standard (z. B. admin)", "No / default (e.g. admin)"),
                 ("unknown", "Weiß ich nicht", "I don't know")]},
    {"id": "limit", "de": "Gibt es eine Sicherheitsgrenze in Hardware (Sicherheitsthermostat / Abtau-Zeitrelais), die unabhängig vom Regler abschaltet?",
     "en": "Is there a hardware safety limit (safety thermostat / defrost timer relay) that switches off independently of the controller?",
     "options": [("yes", "Ja", "Yes"), ("no", "Nein", "No"), ("unknown", "Weiß ich nicht", "I don't know")]},
    {"id": "alarm", "de": "Meldet ein unabhängiger Temperatur-Alarm zu warme Kühlung aufs Handy?",
     "en": "Does an independent temperature alarm notify a phone when cooling gets too warm?",
     "options": [("yes", "Ja, unabhängiger Fühler", "Yes, independent sensor"),
                 ("controller", "Nur über die Kältesteuerung selbst", "Only via the controller itself"),
                 ("no", "Nein", "No")]},
    {"id": "night", "de": "Ist nachts jemand erreichbar, der in 30 Minuten vor Ort sein kann?",
     "en": "Is someone reachable at night who can be on site within 30 minutes?",
     "options": [("yes", "Ja", "Yes"), ("no", "Nein", "No")]},
    {"id": "firmware", "de": "Wurde die Software der Kältesteuerung in den letzten 2 Jahren aktualisiert?",
     "en": "Was the controller software updated in the last 2 years?",
     "options": [("yes", "Ja", "Yes"), ("no", "Nein", "No"), ("unknown", "Weiß ich nicht", "I don't know")]},
]

SEV_ORDER = {"krit": 0, "hoch": 1, "mittel": 2, "info": 3}
SEV_LABEL = {"krit": ("KRITISCH", "CRITICAL"), "hoch": ("HOCH", "HIGH"), "mittel": ("MITTEL", "MEDIUM"), "info": ("INFO", "INFO")}

# ---------------------------------------------------------------- Maßnahmen
MEASURES = {
    "close_forward": {"cost": "0 €", "who": ("Sie selbst / IT-Bekannter, 10 Min.", "You / IT-savvy friend, 10 min"),
        "de": "Portfreigabe im Router löschen und UPnP ausschalten. Die Kältesteuerung darf nie direkt aus dem Internet erreichbar sein.",
        "en": "Delete the router port forwarding and switch off UPnP. The refrigeration controller must never be directly reachable from the internet."},
    "password": {"cost": "0 €", "who": ("Kälte-Monteur oder Sie selbst, 10 Min.", "Technician or you, 10 min"),
        "de": "Werks-Passwort an jeder Steuerung ändern (mind. 12 Zeichen, nicht das Datum, nicht der Firmenname). Passwort im Tresor/Ordner notieren.",
        "en": "Change the factory password on every controller (at least 12 characters, not the date or company name). Keep it in a safe place."},
    "secure_remote": {"cost": "0–150 €", "who": ("Kälte-Monteur / IT", "Technician / IT"),
        "de": "Fernwartung nur noch über einen gesicherten Zugang (VPN, z. B. WireGuard im Router), der bei Bedarf eingeschaltet wird.",
        "en": "Remote maintenance only through a secured access (VPN, e.g. WireGuard in the router) that is switched on when needed."},
    "safety_limit": {"cost": "ca. 50–250 € inkl. Einbau", "who": ("Elektro-/Kältefachbetrieb, 1–2 h", "Electrical/refrigeration contractor, 1–2 h"),
        "de": "Harte Sicherheitsgrenze nachrüsten: Sicherheitsthermostat trennt die Abtauheizung bei zu hoher Raumtemperatur, Zeitrelais begrenzt jede Abtauung. Nicht per Netz steuerbar, daher nicht aus der Ferne auszuhebeln. Schützt gegen Fernbefehle „Heizen/Abtauen“, nicht gegen eine abgeschaltete Kühlung (dafür: unabhängiger Alarm). Brief an den Fachbetrieb liegt diesem Bericht bei.",
        "en": "Retrofit a hard safety limit: a safety thermostat cuts the defrost heater when the room gets too warm, a timer relay limits every defrost. Not network-controlled, so it cannot be overridden remotely. Protects against remote 'heat/defrost' commands, not against cooling being switched off (for that: independent alarm). A letter for the contractor is attached."},
    "alarm": {"cost": "ca. 30–80 €", "who": ("Sie selbst, 30 Min.", "You, 30 min"),
        "de": "Unabhängigen Temperatur-Alarm einrichten (eigener Fühler mit SMS/App-Meldung, eigene Stromversorgung bzw. Batterie). Grenzwert z. B. 8 °C bei Plus-Kühlung, −15 °C bei Tiefkühlung.",
        "en": "Install an independent temperature alarm (own sensor with SMS/app alert, own power or battery). Threshold e.g. 8 °C for chilled, −15 °C for frozen."},
    "night": {"cost": "0 €", "who": ("Inhaber", "Owner"),
        "de": "Rufbereitschaft für die Nacht festlegen und die Notfallkarte (in diesem Bericht) an den Schaltschrank hängen.",
        "en": "Define a night on-call person and hang the emergency card (in this report) on the control cabinet."},
    "firmware": {"cost": "meist im Wartungsvertrag", "who": ("Kälte-Monteur", "Technician"),
        "de": "Software der Kältesteuerung beim nächsten Wartungstermin aktualisieren lassen.",
        "en": "Have the controller software updated at the next maintenance visit."},
    "risky_ports": {"cost": "0 €", "who": ("Kälte-Monteur / IT", "Technician / IT"),
        "de": "Unnötige, unverschlüsselte Dienste (Telnet, FTP, Modbus, VNC) an der Steuerung abschalten oder per Router nur für das Wartungsgerät erlauben.",
        "en": "Switch off unneeded unencrypted services (Telnet, FTP, Modbus, VNC) on the controller or allow them only for the maintenance device."},
    "segment": {"cost": "0–60 €", "who": ("IT-Bekannter", "IT-savvy friend"),
        "de": "Kältesteuerung in ein eigenes Netz (Gast-/VLAN-Netz) trennen – nicht im selben WLAN wie Kasse und Kunden.",
        "en": "Put the refrigeration controllers into a separate network (guest/VLAN) – not on the same Wi-Fi as tills and customers."},
}
MEASURES["router_manual"] = {"cost": "0 €", "who": ("Sie selbst / IT-Bekannter, 10 Min.", "You / IT-savvy friend, 10 min"),
    "de": "Im Router-Menü unter „Portfreigaben“ (Fritzbox: Internet → Freigaben) nachsehen. Von Hand angelegte Freigaben – typisch für Fernwartung durch den Monteur – sieht Kühl-Check über UPnP nicht.",
    "en": "Check the router menu under 'Port forwarding'. Manually created forwardings – typical for technician remote access – are not visible to Kühl-Check via UPnP."}
MEASURE_ORDER = ["close_forward", "router_manual", "password", "safety_limit", "alarm", "secure_remote", "risky_ports", "night", "segment", "firmware"]


VPN_HINTS = ("tailscale", "wireguard", "zerotier", "openvpn", "nebula")


# Steuerungs-/Industrieprotokolle: eine Freigabe darauf ist auch ohne erkanntes Gerät kritisch
OT_PROTO_PORTS = (502, 4840)


def is_vpn_mapping(m: dict) -> bool:
    """Automatische Freigaben von VPN-Software sind gewollt und kein Risiko für die Kühlung.

    Der Beschreibungstext ist frei setzbar – er allein reicht nicht. VPN-Tunnel laufen über UDP und
    nie auf einem der bekannten Steuerungs-/Web-/Fernwartungs-Ports.
    """
    return (any(h in (m.get("description") or "").lower() for h in VPN_HINTS)
            and (m.get("protocol") or "").upper() == "UDP"
            and m.get("internal_port") not in PORTS)


def _f(sev, de, en, measures, detail=""):
    return {"sev": sev, "de": de, "en": en, "measures": measures, "detail": detail}


def assess(answers: dict, scan: dict | None = None, router: dict | None = None, internet: dict | None = None,
           goods_value_eur: float = 0.0) -> dict:
    a = answers or {}
    devices = (scan or {}).get("devices", [])
    controllers = [d for d in devices if d.get("is_controller")]
    ot = [d for d in devices if d.get("is_ot")]
    ot_ips = {d["ip"] for d in ot}
    findings = []

    # --- Router-Freigaben auf Steuerungen (genau das Muster des Vorfalls)
    maps = (router or {}).get("mappings", [])
    # kritisch: Freigabe auf ein erkanntes OT-Gerät ODER auf ein Steuerungsprotokoll (auch ohne Netz-Scan)
    exposed = [m for m in maps if m.get("enabled", True)
               and (m.get("internal_ip") in ot_ips or m.get("internal_port") in OT_PROTO_PORTS)]
    if exposed:
        lst = ", ".join(f"{m['internal_ip']}:{m['internal_port']} ← extern {m['external_port']}" for m in exposed)
        findings.append(_f("krit", "Kältesteuerung ist per Portfreigabe direkt aus dem Internet erreichbar.",
                           "Refrigeration controller is directly reachable from the internet via port forwarding.",
                           ["close_forward", "password", "secure_remote", "safety_limit"], lst))
    other_maps = [m for m in maps if m not in exposed and m.get("enabled", True) and not is_vpn_mapping(m)]
    risky_maps = [m for m in other_maps if m.get("internal_port") in RISKY_PORTS]
    if risky_maps:
        lst = ", ".join(f"{m['internal_ip']}:{m['internal_port']} ({PORTS[m['internal_port']][0]})" for m in risky_maps[:8])
        findings.append(_f("hoch", "Portfreigabe auf einen unsicheren Dienst (Telnet/FTP/MQTT/VNC) – von außen erreichbar.",
                           "Port forwarding to an insecure service (Telnet/FTP/MQTT/VNC) – reachable from outside.",
                           ["close_forward", "risky_ports"], lst))
        other_maps = [m for m in other_maps if m not in risky_maps]
    if other_maps:
        lst = ", ".join(f"{m['internal_ip']}:{m['internal_port']} ({m.get('description') or '?'})" for m in other_maps[:8])
        findings.append(_f("mittel", "Weitere Portfreigaben im Router – prüfen, ob sie noch gebraucht werden.",
                           "Further port forwardings in the router – check whether they are still needed.", ["close_forward"], lst))

    if router is not None:
        findings.append(_f("info", "Router-Abfrage sieht nur per UPnP angelegte Freigaben. Von Hand im Router eingerichtete Freigaben (typisch für Monteur-Fernwartung) sind hier nicht sichtbar – bitte im Router-Menü prüfen.",
                           "The router query only sees UPnP-created forwardings. Forwardings set up manually in the router (typical for technician remote access) are not visible here – please check the router menu.",
                           ["router_manual"]))

    # --- Internet-Sicht
    inet_ports = set((internet or {}).get("ports", []))
    web_or_ot = inet_ports & {23, 80, 443, 502, 1883, 4840, 5900, 8000, 8080, 8081, 8443}
    if web_or_ot:
        findings.append(_f("krit" if (controllers or exposed) else "hoch",
                           "Ihr Internet-Anschluss zeigt von außen offene Steuerungs-/Web-Ports: " + ", ".join(map(str, sorted(web_or_ot))),
                           "Your internet connection shows open control/web ports from outside: " + ", ".join(map(str, sorted(web_or_ot))),
                           ["close_forward", "password"], "Quelle/Source: Shodan InternetDB"))
    if (internet or {}).get("vulns"):
        findings.append(_f("hoch", "Für Ihren Anschluss sind öffentlich Schwachstellen (CVE) gelistet.",
                           "Public vulnerabilities (CVE) are listed for your connection.", ["firmware", "close_forward"],
                           ", ".join(internet["vulns"][:8])))

    # --- Geräte im lokalen Netz
    for d in controllers:
        plain = d.get("web_port") in (80, 8000, 8080, 8081)
        findings.append(_f("mittel" if plain else "info",
                           f"Kältesteuerung erkannt: {d['vendor']} ({d['product']}) unter {d['ip']}" + (" – Web-Oberfläche unverschlüsselt (HTTP)." if plain else "."),
                           f"Refrigeration controller detected: {d['vendor']} ({d['product']}) at {d['ip']}" + (" – web interface unencrypted (HTTP)." if plain else "."),
                           ["password", "segment"], d.get("title", "")))
    for d in devices:
        rp = [p for p in d["ports"] if p in RISKY_PORTS]
        if rp and d.get("is_ot"):
            names = ", ".join(f"{p} {PORTS[p][0]}" for p in rp)
            findings.append(_f("hoch", f"Unsichere Dienste an Steuerung {d['ip']}: {names}",
                               f"Insecure services on controller {d['ip']}: {names}", ["risky_ports", "segment"]))

    # --- Fragebogen
    remote, pw, limit, alarm, night, fw = (a.get(k) for k in ("remote", "password", "limit", "alarm", "night", "firmware"))
    if remote == "portforward":
        findings.append(_f("krit", "Fernwartung über Portfreigabe – laut Berichten genau der Weg der Angriffe auf Supermarkt-Kühlungen im Herbst 2026.",
                           "Remote maintenance via port forwarding – according to reports exactly the path of the attacks on supermarket refrigeration in autumn 2026.",
                           ["close_forward", "secure_remote", "password", "safety_limit"]))
    if pw == "no":
        findings.append(_f("krit" if remote in ("portforward", "unknown", "cloud") or exposed else "hoch",
                           "Werks-Passwort ist noch aktiv. Standard-Logins wie „admin“ sind öffentlich bekannt.",
                           "Factory password is still active. Default logins like 'admin' are publicly known.", ["password"]))
    elif pw == "unknown":
        findings.append(_f("hoch", "Unklar, ob das Werks-Passwort geändert wurde.", "Unclear whether the factory password was changed.", ["password"]))
    if remote == "unknown":
        findings.append(_f("hoch", "Unklar, wie die Anlage von außen erreichbar ist – beim Monteur nachfragen.",
                           "Unclear how the system is reachable from outside – ask your technician.", ["secure_remote"]))
    if limit != "yes":
        findings.append(_f("hoch", "Keine harte Sicherheitsgrenze: Ein Fernbefehl „Abtauen/Heizen“ würde ungebremst ausgeführt.",
                           "No hard safety limit: a remote 'defrost/heat' command would be executed unchecked.", ["safety_limit"]))
    if alarm != "yes":
        findings.append(_f("hoch",
                           "Kein unabhängiger Temperatur-Alarm" + (" – der Alarm hängt an der Steuerung, die selbst manipuliert werden kann." if alarm == "controller" else "."),
                           "No independent temperature alarm" + (" – the alarm depends on the controller, which itself can be manipulated." if alarm == "controller" else "."),
                           ["alarm"]))
    if night == "no":
        findings.append(_f("mittel", "Nachts ist niemand schnell vor Ort.", "Nobody can be on site quickly at night.", ["night", "alarm"]))
    if fw in ("no", "unknown"):
        findings.append(_f("mittel", "Software der Steuerung vermutlich veraltet.", "Controller software probably outdated.", ["firmware"]))

    findings.sort(key=lambda f: SEV_ORDER[f["sev"]])
    worst = findings[0]["sev"] if findings else "info"
    ampel = "rot" if worst == "krit" else "gelb" if worst in ("hoch", "mittel") else "gruen"

    needed = []
    for f in findings:
        for m in f["measures"]:
            if m not in needed:
                needed.append(m)
    if "safety_limit" not in needed and limit != "yes":
        needed.append("safety_limit")
    needed.sort(key=MEASURE_ORDER.index)

    # --- Was verdirbt in einer Nacht? (grob, bewusst einfach)
    if limit == "yes":
        share = 0.05
    elif alarm == "yes" and night == "yes":
        share = 0.3
    elif alarm == "yes":
        share = 0.6
    else:
        share = 1.0
    loss = round(float(goods_value_eur or 0) * share)

    return {"ampel": ampel, "findings": findings, "measures": needed, "loss_eur": loss, "loss_share": share,
            "goods_value_eur": float(goods_value_eur or 0), "controllers": len(controllers), "devices": len(devices),
            "exposed": len(exposed)}
