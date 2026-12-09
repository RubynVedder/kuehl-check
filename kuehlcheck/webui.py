"""Lokale Browser-Oberfläche (nur 127.0.0.1). Kein Konto, keine Cloud."""
from __future__ import annotations

import json
import os
import pathlib
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import VERSION, exposure, netscan, upnp
from .assess import QUESTIONS, assess
from .report import build_report

UI = pathlib.Path(__file__).with_name("ui.html")
REPORT_DIR = pathlib.Path(os.environ.get("KUEHLCHECK_REPORTS", pathlib.Path.home() / "Kuehl-Check-Berichte"))


class App:
    def __init__(self, igd_url: str | None = None, default_targets: str | None = None, ports=None):
        self.igd_url = igd_url
        self.ports = ports
        self.default_targets = default_targets
        self.progress = {"done": 0, "total": 0, "phase": ""}


def make_handler(app: App):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code, body, ctype="application/json; charset=utf-8"):
            data = body if isinstance(body, bytes) else body.encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _json(self, obj, code=200):
            self._send(code, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                return self._send(200, UI.read_bytes(), "text/html; charset=utf-8")
            if self.path == "/api/info":
                return self._json({"version": VERSION, "questions": QUESTIONS,
                                   "network": app.default_targets or netscan.default_network()})
            if self.path == "/api/progress":
                return self._json(app.progress)
            self._send(404, "{}")

        def do_POST(self):
            # Nur Aufrufe von der eigenen Oberfläche annehmen
            host = self.headers.get("Host", "")
            if not (host.startswith("127.0.0.1") or host.startswith("localhost")):
                return self._json({"error": "forbidden"}, 403)
            n = int(self.headers.get("Content-Length") or 0)
            req = json.loads(self.rfile.read(n) or b"{}")
            try:
                if self.path == "/api/scan":
                    return self._json(self._scan(req))
                if self.path == "/api/report":
                    return self._json(self._report(req))
            except (ValueError, netscan.NotLocalError) as ex:
                return self._json({"error": str(ex)}, 400)
            self._send(404, "{}")

        def _scan(self, req):
            out = {}
            app.progress = {"done": 0, "total": 0, "phase": "net"}
            out["scan"] = netscan.scan(req.get("targets") or app.default_targets, app.ports,
                                       progress=lambda d, t: app.progress.update(done=d, total=t))
            if req.get("router", True):
                app.progress["phase"] = "router"
                out["router"] = upnp.port_mappings(app.igd_url)
            if req.get("internet"):
                app.progress["phase"] = "internet"
                out["internet"] = exposure.internet_view()
            app.progress["phase"] = "done"
            return out

        def _report(self, req):
            lang = "en" if req.get("lang") == "en" else "de"
            res = assess(req.get("answers", {}), req.get("scan"), req.get("router"), req.get("internet"),
                         float(req.get("goods_value") or 0))
            html = build_report(res, lang, req.get("business", ""), req.get("scan"), req.get("router"), req.get("internet"))
            REPORT_DIR.mkdir(parents=True, exist_ok=True)
            import datetime
            f = REPORT_DIR / f"Kuehl-Check-{datetime.datetime.now():%Y-%m-%d_%H-%M-%S}.html"
            f.write_text(html, encoding="utf-8")
            home = str(pathlib.Path.home())
            shown = "~" + str(f)[len(home):] if str(f).startswith(home) else str(f)
            return {"result": res, "html": html, "file": str(f), "file_display": shown}

    return H


def serve(port: int = 0, open_browser: bool = True, igd_url: str | None = None, default_targets: str | None = None, ports=None):
    app = App(igd_url, default_targets, ports)
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(app))
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"Kühl-Check {VERSION} läuft: {url}  (Beenden mit Strg+C)")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return srv
