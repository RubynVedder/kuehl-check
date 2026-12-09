"""Internet-Sicht (freiwillig): Was sieht die Welt von meinem Anschluss?

Nutzt zwei kostenlose Dienste ohne Konto: die eigene öffentliche Adresse (ipify) und die
öffentliche Kurzauskunft von Shodan InternetDB (welche Ports von außen bekannt offen sind).
Dabei wird die öffentliche IP-Adresse an diese Dienste übermittelt – deshalb nur auf Wunsch.
"""
from __future__ import annotations

import json
import os
import urllib.request

IPIFY = os.environ.get("KUEHLCHECK_IPIFY", "https://api.ipify.org?format=json")
INTERNETDB = os.environ.get("KUEHLCHECK_INTERNETDB", "https://internetdb.shodan.io/")


def _get(url: str, timeout: float):
    req = urllib.request.Request(url, headers={"User-Agent": "Kuehl-Check/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def internet_view(public_ip: str | None = None, timeout: float = 8.0) -> dict:
    try:
        ip = public_ip or _get(IPIFY, timeout)["ip"]
    except Exception as e:
        return {"public_ip": "", "ports": [], "vulns": [], "error": f"öffentliche Adresse nicht ermittelbar: {e}"}
    try:
        d = _get(INTERNETDB + ip, timeout)
    except urllib.error.HTTPError as e:
        if e.code == 404:  # nichts bekannt = gut
            return {"public_ip": ip, "ports": [], "vulns": [], "error": None}
        return {"public_ip": ip, "ports": [], "vulns": [], "error": f"InternetDB: {e}"}
    except Exception as e:
        return {"public_ip": ip, "ports": [], "vulns": [], "error": f"InternetDB: {e}"}
    return {"public_ip": ip, "ports": sorted(d.get("ports", [])), "vulns": d.get("vulns", [])[:20],
            "hostnames": d.get("hostnames", [])[:5], "error": None}
