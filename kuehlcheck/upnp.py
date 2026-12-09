"""Router fragen: Welche Portfreigaben (UPnP) gibt es? Nur lesend.

Viele Kältesteuerungen wurden 'für die Fernwartung' per Portfreigabe ins Internet gestellt –
oft automatisch per UPnP. Wir lesen die Liste nur aus und ändern nichts.
"""
from __future__ import annotations

import re
import socket
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

SSDP_ADDR = ("239.255.255.250", 1900)
SERVICE_TYPES = (
    "urn:schemas-upnp-org:service:WANIPConnection:2",
    "urn:schemas-upnp-org:service:WANIPConnection:1",
    "urn:schemas-upnp-org:service:WANPPPConnection:1",
)


def discover_igd(timeout: float = 2.5) -> str | None:
    msg = (
        "M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: \"ssdp:discover\"\r\nMX: 2\r\n"
        "ST: urn:schemas-upnp-org:device:InternetGatewayDevice:1\r\n\r\n"
    ).encode()
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    s.settimeout(timeout)
    try:
        s.sendto(msg, SSDP_ADDR)
        while True:
            data, _ = s.recvfrom(4096)
            m = re.search(rb"(?im)^location:\s*(\S+)", data)
            if m:
                return m.group(1).decode()
    except OSError:
        return None
    finally:
        s.close()


def _control_url(desc_url: str, timeout: float) -> tuple[str, str] | None:
    xml = urllib.request.urlopen(desc_url, timeout=timeout).read()
    root = ET.fromstring(xml)
    for svc in root.iter():
        if not svc.tag.endswith("service"):
            continue
        st = next((c.text for c in svc if c.tag.endswith("serviceType")), "")
        cu = next((c.text for c in svc if c.tag.endswith("controlURL")), "")
        if st in SERVICE_TYPES and cu:
            return urllib.parse.urljoin(desc_url, cu), st
    return None


def _soap(url: str, st: str, action: str, args: dict, timeout: float) -> dict:
    body = "".join(f"<{k}>{v}</{k}>" for k, v in args.items())
    env = (
        '<?xml version="1.0"?><s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" '
        's:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/"><s:Body>'
        f'<u:{action} xmlns:u="{st}">{body}</u:{action}></s:Body></s:Envelope>'
    ).encode()
    req = urllib.request.Request(url, data=env, headers={
        "Content-Type": 'text/xml; charset="utf-8"', "SOAPAction": f'"{st}#{action}"'})
    xml = urllib.request.urlopen(req, timeout=timeout).read()
    root = ET.fromstring(xml)
    out = {}
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag.startswith("New"):
            out[tag[3:]] = (el.text or "").strip()
    return out


def port_mappings(desc_url: str | None = None, timeout: float = 3.0, limit: int = 128) -> dict:
    """{'router': url|None, 'mappings': [...], 'error': str|None}"""
    try:
        desc_url = desc_url or discover_igd()
        if not desc_url:
            return {"router": None, "mappings": [], "external_ip": "", "error": "kein UPnP-Router gefunden"}
        cu = _control_url(desc_url, timeout)
        if not cu:
            return {"router": desc_url, "mappings": [], "external_ip": "", "error": "Router bietet keine Portliste an"}
        url, st = cu
        ext = ""
        try:
            ext = _soap(url, st, "GetExternalIPAddress", {}, timeout).get("ExternalIPAddress", "")
        except Exception:
            pass
        maps = []
        for i in range(limit):
            try:
                r = _soap(url, st, "GetGenericPortMappingEntry", {"NewPortMappingIndex": i}, timeout)
            except Exception:
                break
            if not r:
                break
            maps.append({
                "external_port": int(r.get("ExternalPort") or 0),
                "protocol": r.get("Protocol", ""),
                "internal_ip": r.get("InternalClient", ""),
                "internal_port": int(r.get("InternalPort") or 0),
                "description": r.get("PortMappingDescription", ""),
                "enabled": r.get("Enabled", "1") not in ("0", "false"),
            })
        return {"router": desc_url, "mappings": maps, "external_ip": ext, "error": None}
    except Exception as e:  # Router antwortet nicht sauber – Check läuft trotzdem weiter
        return {"router": desc_url, "mappings": [], "external_ip": "", "error": f"Router-Abfrage fehlgeschlagen: {e}"}
