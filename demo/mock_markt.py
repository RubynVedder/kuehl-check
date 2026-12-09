"""Simuliertes Laden-Netz für Demo, Video und Tests – läuft komplett auf diesem Rechner (127.0.0.x).

Geräte (alle fiktiv, nur Startseiten-Attrappen):
  127.0.0.21  Kältesteuerung „Danfoss AK-SM“-Attrappe, per Router-Portfreigabe nach außen freigegeben
  127.0.0.22  Kältesteuerung „Dixell XWEB“-Attrappe
  127.0.0.23  Kältesteuerung „Carel pCOWeb“-Attrappe, zusätzlich VNC (5900) offen
  127.0.0.30  Netzwerkdrucker
  127.0.0.31  Kassen-Server (HTTPS, 8443)
  127.0.0.1   Router mit UPnP-Portliste
Web-Ports 8080/8081/8000 – auf diesem Rechner belegte Ports werden übersprungen.
Start:  python demo/mock_markt.py   (Strg+C beendet)
"""
import socket
import socketserver
import ssl
import pathlib
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Wunsch-Ports je Gerät; belegte Ports auf diesem Rechner werden übersprungen
WEB_PORTS = (8080, 8081, 8000)
PAGES = [
    ("127.0.0.21", WEB_PORTS, "Danfoss AK-SM 800 Store Manager", "Danfoss ADAP-KOOL – Kühlstellen-Übersicht (Demo-Attrappe)"),
    ("127.0.0.22", WEB_PORTS, "XWEB EVO – Dixell", "Dixell XWEB Supervisor (Demo-Attrappe)"),
    ("127.0.0.23", WEB_PORTS, "pCOWeb – Carel", "Carel pCOWeb Kühlraum-Regler (Demo-Attrappe)"),
    ("127.0.0.30", WEB_PORTS, "Laserdrucker Büro", "Druckerstatus"),
    ("127.0.0.31", (8443,), "Kasse – Filialserver", "Kassensystem"),
]
EXTRA_TCP = [("127.0.0.23", 5900)]

IGD_DESC = """<?xml version="1.0"?><root xmlns="urn:schemas-upnp-org:device-1-0"><device>
<deviceType>urn:schemas-upnp-org:device:InternetGatewayDevice:1</deviceType><friendlyName>Demo-Router</friendlyName>
<deviceList><device><deviceList><device><serviceList><service>
<serviceType>urn:schemas-upnp-org:service:WANIPConnection:1</serviceType><controlURL>/ctl/IPConn</controlURL>
</service></serviceList></device></deviceList></device></deviceList></device></root>"""
MAPPINGS = [  # Port der Kältesteuerung wird beim Start eingesetzt
    [8080, "TCP", "127.0.0.21", 8080, "Fernwartung Kaelte"],
    [3389, "TCP", "127.0.0.40", 3389, "Buero-PC"],
]


def page_handler(title, body):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            html = f"<!DOCTYPE html><html><head><title>{title}</title></head><body><h1>{body}</h1><form><input name=user><input type=password></form></body></html>".encode()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Server", "lighttpd")
            self.send_header("Content-Length", str(len(html))); self.end_headers(); self.wfile.write(html)
    return H


class IGD(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _x(self, code, xml):
        b = xml.encode(); self.send_response(code); self.send_header("Content-Type", "text/xml"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self): self._x(200, IGD_DESC)
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
        act = self.headers.get("SOAPAction", "").split("#")[-1].strip('"')
        env = lambda inner: f'<?xml version="1.0"?><s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/"><s:Body>{inner}</s:Body></s:Envelope>'
        if act == "GetExternalIPAddress":
            return self._x(200, env('<u:GetExternalIPAddressResponse xmlns:u="x"><NewExternalIPAddress>203.0.113.7</NewExternalIPAddress></u:GetExternalIPAddressResponse>'))
        if act == "GetGenericPortMappingEntry":
            import re
            i = int(re.search(r"<NewPortMappingIndex>(\d+)<", body).group(1))
            if i >= len(MAPPINGS):
                return self._x(500, env("<s:Fault><faultstring>UPnPError</faultstring></s:Fault>"))
            ep, pr, ip, ipt, d = MAPPINGS[i]
            return self._x(200, env(f'<u:GetGenericPortMappingEntryResponse xmlns:u="x"><NewRemoteHost></NewRemoteHost><NewExternalPort>{ep}</NewExternalPort>'
                                    f'<NewProtocol>{pr}</NewProtocol><NewInternalPort>{ipt}</NewInternalPort><NewInternalClient>{ip}</NewInternalClient>'
                                    f'<NewEnabled>1</NewEnabled><NewPortMappingDescription>{d}</NewPortMappingDescription></u:GetGenericPortMappingEntryResponse>'))
        self._x(500, env("<s:Fault/>"))


def _cert():
    """Selbstsigniertes Zertifikat NUR für die Demo-Kasse (öffentlich, ohne Sicherheitsbedeutung)."""
    here = pathlib.Path(__file__).resolve().parent
    return str(here / "demo-cert.pem"), str(here / "demo-key.pem")


class Tcp(socketserver.BaseRequestHandler):
    def handle(self): self.request.sendall(b"RFB 003.008\n")


def _bind(ip, ports, factory):
    for port in ports:
        try:
            return factory((ip, port)), port
        except OSError:
            continue
    raise OSError(f"kein freier Port für {ip} aus {ports}")


def start(igd_port=0):
    """Startet das Demo-Netz. Rückgabe: (Server, UPnP-URL, benutzte Ports)."""
    servers, used = [], set()
    for ip, ports, title, body in PAGES:
        s, port = _bind(ip, ports, lambda a, t=title, b=body: ThreadingHTTPServer(a, page_handler(t, b)))
        used.add(port)
        if ip == "127.0.0.21":
            MAPPINGS[0][0] = MAPPINGS[0][3] = port
        if port == 8443:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(*_cert())
            s.socket = ctx.wrap_socket(s.socket, server_side=True)
        servers.append(s)
    for ip, port in EXTRA_TCP:
        try:
            servers.append(socketserver.ThreadingTCPServer((ip, port), Tcp)); used.add(port)
        except OSError:
            pass
    igd = ThreadingHTTPServer(("127.0.0.1", igd_port), IGD)
    servers.append(igd)
    for s in servers:
        s.daemon_threads = True
        threading.Thread(target=s.serve_forever, daemon=True).start()
    return servers, f"http://127.0.0.1:{igd.server_address[1]}/desc.xml", sorted(used)


if __name__ == "__main__":
    srv, igd, ports = start()
    print("Demo-Laden-Netz läuft (127.0.0.21–31), Ports", ports, "– Router-UPnP:", igd)
    print("Kühl-Check dazu starten:  python run.py --demo")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        sys.exit(0)
