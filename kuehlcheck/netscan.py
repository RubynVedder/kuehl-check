"""Netz-Check: findet Kühl-/Kältesteuerungen im EIGENEN lokalen Netz.

Nur lesend: Verbindungsaufbau zu typischen Ports und Abruf der Startseite.
Es wird nichts angemeldet, kein Passwort probiert, nichts verändert.
Öffentliche (Internet-)Adressen werden grundsätzlich abgelehnt.
"""
from __future__ import annotations

import html
import ipaddress
import re
import socket
import ssl
import http.client
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, asdict

from .signatures import HTTP_PORTS, PORTS, RISKY_PORTS, TLS_PORTS, match_controller

MAX_HOSTS = 1024


class NotLocalError(ValueError):
    pass


@dataclass
class Device:
    ip: str
    ports: list[int] = field(default_factory=list)
    title: str = ""
    server: str = ""
    vendor: str = ""
    product: str = ""
    confidence: str = ""
    web_port: int | None = None

    @property
    def is_controller(self) -> bool:
        return bool(self.vendor)

    @property
    def is_ot(self) -> bool:
        return self.is_controller or 502 in self.ports or 4840 in self.ports

    def to_dict(self):
        d = asdict(self)
        d["is_controller"] = self.is_controller
        d["is_ot"] = self.is_ot
        return d


def own_ip() -> str:
    """Eigene LAN-Adresse ermitteln (UDP-'connect' sendet kein Paket)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def default_network() -> str:
    ip = own_ip()
    return str(ipaddress.ip_network(ip + "/24", strict=False))


def parse_targets(spec: str) -> list[str]:
    """'192.168.1.0/24', '192.168.1.10', '127.0.0.2-127.0.0.9' oder Komma-Liste. Nur lokale Adressen."""
    hosts: list[str] = []
    for part in [p.strip() for p in spec.split(",") if p.strip()]:
        if "-" in part:
            a, b = (ipaddress.ip_address(x.strip()) for x in part.split("-", 1))
            if int(b) < int(a):
                a, b = b, a
            if int(b) - int(a) + 1 > MAX_HOSTS:
                raise ValueError(f"Bereich zu groß (max. {MAX_HOSTS} Adressen)")
            addrs = [ipaddress.ip_address(i) for i in range(int(a), int(b) + 1)]
        else:
            net = ipaddress.ip_network(part, strict=False)
            if net.num_addresses > MAX_HOSTS:
                raise ValueError(f"Netz zu groß (max. {MAX_HOSTS} Adressen, z. B. /24)")
            addrs = list(net.hosts()) if net.num_addresses > 2 else list(net)
        for a in addrs:
            if not (a.is_private or a.is_loopback or a.is_link_local):
                raise NotLocalError(f"{a} ist keine lokale Adresse – Kühl-Check prüft nur das eigene Netz.")
            hosts.append(str(a))
    return list(dict.fromkeys(hosts))


def _port_open(ip: str, port: int, timeout: float) -> bool:
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return True
    except OSError:
        return False


_TITLE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)


def fetch_page(ip: str, port: int, timeout: float = 2.0, path: str = "/") -> tuple[int, str, str]:
    """(Status, Server-Kopfzeile, Text) der Startseite; folgt einer Weiterleitung auf demselben Gerät."""
    for _ in range(2):
        if port in TLS_PORTS:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            conn = http.client.HTTPSConnection(ip, port, timeout=timeout, context=ctx)
        else:
            conn = http.client.HTTPConnection(ip, port, timeout=timeout)
        try:
            conn.request("GET", path, headers={"User-Agent": "Kuehl-Check/1.0 (lokaler Sicherheits-Check)"})
            r = conn.getresponse()
            body = r.read(65536).decode("utf-8", "replace")
            server = r.getheader("Server", "") or ""
            loc = r.getheader("Location", "")
            if r.status in (301, 302, 303, 307, 308) and loc.startswith("/"):
                path = loc
                continue
            return r.status, server, body
        finally:
            conn.close()
    return 0, "", ""


def probe_host(ip: str, ports=None, timeout: float = 0.6) -> Device | None:
    ports = ports or list(PORTS)
    open_ports = [p for p in ports if _port_open(ip, p, timeout)]
    if not open_ports:
        return None
    dev = Device(ip=ip, ports=open_ports)
    for p in [p for p in HTTP_PORTS if p in open_ports]:
        try:
            _status, server, body = fetch_page(ip, p)
        except (OSError, http.client.HTTPException, ssl.SSLError):
            continue
        m = _TITLE.search(body)
        title = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip()[:120] if m else ""
        hit = match_controller(" ".join((title, server, body)))
        if not dev.title:
            dev.title, dev.server, dev.web_port = title, server[:80], p
        if hit:
            dev.vendor, dev.product, dev.confidence = hit
            dev.title, dev.server, dev.web_port = title, server[:80], p
            break
    return dev


def scan(targets: str | None = None, ports=None, timeout: float = 0.6, workers: int = 128, progress=None) -> dict:
    spec = targets or default_network()
    hosts = parse_targets(spec)
    devices: list[Device] = []
    done = 0
    with ThreadPoolExecutor(max_workers=min(workers, max(1, len(hosts)))) as ex:
        for d in ex.map(lambda h: probe_host(h, ports, timeout), hosts):
            done += 1
            if progress:
                progress(done, len(hosts))
            if d:
                devices.append(d)
    devices.sort(key=lambda d: (not d.is_controller, not d.is_ot, ipaddress.ip_address(d.ip)))
    return {"network": spec, "hosts_checked": len(hosts), "devices": [d.to_dict() for d in devices]}


def risky_ports(dev: dict) -> list[int]:
    return [p for p in dev["ports"] if p in RISKY_PORTS]
