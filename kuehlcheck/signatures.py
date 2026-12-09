"""Erkennungsmerkmale für Kälte-/Kühlsteuerungen und andere OT-Geräte.

Erkennung erfolgt nur anhand dessen, was ein Gerät von sich aus anzeigt (Startseite, Titel,
Server-Kopfzeile). Es wird nichts angemeldet, nichts verändert.
"""
import re

# (Hersteller, Produktfamilie, Muster, Sicherheit)
CONTROLLER_SIGNATURES = [
    ("Danfoss", "ADAP-KOOL / AK-SM / AK-CC", r"danfoss|adap-?kool|\bak-?(?:sm|sc|cc|pc)\s?\d", "hoch"),
    ("Copeland / Dixell", "XWEB / Dixell", r"dixell|\bxweb|copeland|emerson climate", "hoch"),
    ("Carel", "pCOWeb / boss / PlantVisor", r"\bcarel\b|pcoweb|plantvisor|boss[ -]?mini", "hoch"),
    ("Eliwell", "Televis", r"eliwell|televis", "hoch"),
    ("Wurm", "Frigolink", r"wurm|frigolink", "hoch"),
    ("Kiconex", "Kiconex", r"kiconex", "hoch"),
    ("Resource Data Management", "Data Manager", r"resourcedm|resource data management", "hoch"),
    ("unbekannt", "Kälte-/Kühlsteuerung (Hinweis im Text)",
     r"k(?:ü|ue)hl(?:raum|stelle|zelle|möbel|regler)|k(?:ä|ae)lte(?:anlage|regler|steuerung)|refrigerat|cold ?room|defrost|abtau", "mittel"),
]

# Ports, die auf einer Kühl-/Gebäudesteuerung im Laden-Netz auffallen
PORTS = {
    21: ("FTP", "unverschlüsselte Dateiübertragung"),
    22: ("SSH", "Fernwartungs-Konsole"),
    23: ("Telnet", "unverschlüsselte Fernsteuerung – veraltet"),
    80: ("HTTP", "Web-Oberfläche ohne Verschlüsselung"),
    443: ("HTTPS", "Web-Oberfläche"),
    502: ("Modbus/TCP", "Industrieprotokoll ohne Passwort"),
    1883: ("MQTT", "IoT-Nachrichten, oft ohne Passwort"),
    4840: ("OPC UA", "Industrieprotokoll"),
    5900: ("VNC", "Bildschirm-Fernsteuerung"),
    8000: ("HTTP-alt", "Web-Oberfläche"),
    8080: ("HTTP-alt", "Web-Oberfläche"),
    8081: ("HTTP-alt", "Web-Oberfläche"),
    8443: ("HTTPS-alt", "Web-Oberfläche"),
}
HTTP_PORTS = (80, 443, 8000, 8080, 8081, 8443)
TLS_PORTS = (443, 8443)
RISKY_PORTS = (21, 23, 502, 1883, 5900)

_compiled = [(v, p, re.compile(rx, re.I), c) for v, p, rx, c in CONTROLLER_SIGNATURES]


def match_controller(text: str):
    """Gibt (Hersteller, Produkt, Sicherheit) zurück oder None."""
    for vendor, product, rx, conf in _compiled:
        if rx.search(text or ""):
            return vendor, product, conf
    return None
