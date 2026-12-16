import json
import os
import pathlib
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "demo")]
os.environ["KUEHLCHECK_REPORTS"] = tempfile.mkdtemp()

import mock_markt  # noqa: E402
from kuehlcheck import exposure, netscan, upnp  # noqa: E402
from kuehlcheck.assess import QUESTIONS, assess  # noqa: E402
from kuehlcheck.report import build_report  # noqa: E402
from kuehlcheck.signatures import match_controller  # noqa: E402

BAD = {"remote": "portforward", "password": "no", "limit": "no", "alarm": "no", "night": "no", "firmware": "no"}
GOOD = {"remote": "vpn", "password": "yes", "limit": "yes", "alarm": "yes", "night": "yes", "firmware": "yes"}
DEMO = "127.0.0.20-127.0.0.40"


class Net(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servers, cls.igd, cls.ports = mock_markt.start()
        cls.scan = netscan.scan(DEMO, cls.ports)
        cls.router = upnp.port_mappings(cls.igd)

    @classmethod
    def tearDownClass(cls):
        for s in cls.servers:
            s.shutdown(); s.server_close()

    def test_findet_drei_kaeltesteuerungen(self):
        ctl = {d["ip"]: d["vendor"] for d in self.scan["devices"] if d["is_controller"]}
        self.assertEqual(ctl, {"127.0.0.21": "Danfoss", "127.0.0.22": "Copeland / Dixell", "127.0.0.23": "Carel"})

    def test_drucker_und_kasse_keine_steuerung(self):
        other = {d["ip"] for d in self.scan["devices"] if not d["is_controller"]}
        self.assertEqual(other, {"127.0.0.30", "127.0.0.31"})

    def test_https_geraet_gelesen(self):
        kasse = next(d for d in self.scan["devices"] if d["ip"] == "127.0.0.31")
        self.assertIn("Kasse", kasse["title"])

    def test_upnp_portliste(self):
        self.assertIsNone(self.router["error"])
        self.assertEqual(self.router["external_ip"], "203.0.113.7")
        self.assertEqual([m["internal_ip"] for m in self.router["mappings"]], ["127.0.0.21", "127.0.0.40"])

    def test_vorfallmuster_ist_rot(self):
        r = assess({}, self.scan, self.router)
        self.assertEqual(r["ampel"], "rot")
        self.assertEqual(r["exposed"], 1)
        self.assertEqual(r["measures"][0], "close_forward")

    def test_vnc_an_steuerung_ist_hoch(self):
        r = assess(GOOD, self.scan, {"mappings": []})
        self.assertTrue(any(f["sev"] == "hoch" and "5900" in f["de"] for f in r["findings"]))

    def test_webui_ende_zu_ende(self):
        from kuehlcheck.webui import App, make_handler
        srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(App(self.igd, DEMO, self.ports)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        try:
            self.assertIn("KÜHL", urllib.request.urlopen(base + "/").read().decode())
            info = json.load(urllib.request.urlopen(base + "/api/info"))
            self.assertEqual(len(info["questions"]), len(QUESTIONS))
            post = lambda p, b: json.load(urllib.request.urlopen(urllib.request.Request(base + p, json.dumps(b).encode(), {"Content-Type": "application/json"})))
            net = post("/api/scan", {"targets": DEMO, "router": True})
            rep = post("/api/report", {"lang": "en", "answers": BAD, "goods_value": 40000, "business": "Test", **net})
            self.assertEqual(rep["result"]["ampel"], "rot")
            self.assertEqual(rep["result"]["loss_eur"], 40000)
            self.assertTrue(pathlib.Path(rep["file"]).exists())
            self.assertIn("EMERGENCY CARD", rep["html"])
            # öffentliche Adressen werden abgelehnt
            with self.assertRaises(urllib.error.HTTPError) as cm:
                post("/api/scan", {"targets": "8.8.8.8"})
            self.assertEqual(cm.exception.code, 400)
        finally:
            srv.shutdown(); srv.server_close()


class Logik(unittest.TestCase):
    def test_nur_lokale_adressen(self):
        for bad in ("8.8.8.8", "1.1.1.0/24", "192.168.1.1, 9.9.9.9"):
            with self.assertRaises(netscan.NotLocalError):
                netscan.parse_targets(bad)
        self.assertEqual(len(netscan.parse_targets("192.168.178.0/24")), 254)
        self.assertEqual(netscan.parse_targets("10.0.0.5-10.0.0.3"), ["10.0.0.3", "10.0.0.4", "10.0.0.5"])

    def test_zu_grosses_netz(self):
        with self.assertRaises(ValueError):
            netscan.parse_targets("10.0.0.0/16")

    def test_signaturen(self):
        self.assertEqual(match_controller("<title>AK-SM 820</title>")[0], "Danfoss")
        self.assertEqual(match_controller("XWEB500")[0], "Copeland / Dixell")
        self.assertEqual(match_controller("Kühlraum 2 Übersicht")[2], "mittel")
        self.assertIsNone(match_controller("FRITZ!Box"))
        self.assertIsNone(match_controller("Karl Carelli Bäckerei"))

    def test_gut_geschuetzt_ist_gruen(self):
        r = assess(GOOD, {"devices": []}, {"mappings": []}, None, 30000)
        self.assertEqual(r["ampel"], "gruen")
        self.assertEqual(r["loss_eur"], 1500)

    def test_ohne_grenze_immer_massnahme(self):
        r = assess({**GOOD, "limit": "no"})
        self.assertIn("safety_limit", r["measures"])
        self.assertEqual(r["ampel"], "gelb")

    def test_alarm_an_steuerung_reicht_nicht(self):
        r = assess({**GOOD, "alarm": "controller"})
        self.assertIn("alarm", r["measures"])

    def test_portfreigabe_aus_fragebogen_rot(self):
        self.assertEqual(assess({**GOOD, "remote": "portforward"})["ampel"], "rot")

    def test_bericht_beide_sprachen(self):
        r = assess(BAD, None, None, None, 10000)
        de, en = build_report(r, "de"), build_report(r, "en")
        for s in ("NOTFALLKARTE", "Sicherheitsthermostat", "Maßnahmenplan", "10.000 €"):
            self.assertIn(s, de)
        for s in ("EMERGENCY CARD", "safety thermostat", "action plan", "10,000 €"):
            self.assertIn(s, en)

    def test_bericht_escapet_eingaben(self):
        r = assess({}, {"network": "x", "hosts_checked": 1, "devices": [{"ip": "10.0.0.1", "ports": [80], "title": "<script>x</script>",
                    "server": "", "vendor": "", "product": "", "confidence": "", "web_port": 80, "is_controller": False, "is_ot": False}]})
        html = build_report(r, "de", "<b>Markt</b>", {"network": "x", "hosts_checked": 1, "devices": []})
        self.assertNotIn("<b>Markt</b>", html)
        self.assertNotIn("<script>x", build_report(r, "de", "", {"network": "x", "hosts_checked": 1,
                         "devices": [{"ip": "1", "ports": [80], "title": "<script>x</script>", "server": "", "vendor": "", "product": "", "is_controller": False}]}))

    def test_vpn_freigaben_unbedenklich(self):
        maps = [{"external_port": 41641 + i, "protocol": "UDP", "internal_ip": "192.168.1.5", "internal_port": 41641,
                 "description": "tailscale-portmap", "enabled": True} for i in range(20)]
        r = assess(GOOD, {"devices": []}, {"mappings": maps})
        self.assertEqual(r["ampel"], "gruen")
        html = build_report(r, "de", router={"mappings": maps, "error": None})
        self.assertIn("20 automatische VPN-Freigaben", html)
        self.assertNotIn("41650/UDP", html)

    def test_kein_router(self):
        r = upnp.port_mappings("http://127.0.0.1:9/desc.xml", timeout=0.5)
        self.assertTrue(r["error"])
        self.assertEqual(r["mappings"], [])


class Internet(unittest.TestCase):
    def test_internetdb_auswertung(self):
        class H(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                b = json.dumps({"ip": "203.0.113.7", "ports": [443, 8080], "vulns": ["CVE-2024-0001"]} if "203.0.113.7" in self.path
                               else {"ip": "203.0.113.7"}).encode()
                self.send_response(200 if "203.0.113.7" in self.path or "ipify" in self.path else 404); self.end_headers(); self.wfile.write(b)
        srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_address[1]}/"
        exposure.IPIFY, exposure.INTERNETDB = base + "ipify", base
        try:
            v = exposure.internet_view()
            self.assertEqual(v["ports"], [443, 8080])
            self.assertEqual(v["public_ip"], "203.0.113.7")
            r = assess(GOOD, {"devices": []}, {"mappings": []}, v)
            self.assertTrue(any("8080" in f["de"] for f in r["findings"]))
            self.assertIsNone(exposure.internet_view("198.51.100.1")["error"])  # 404 = nichts bekannt
        finally:
            srv.shutdown(); srv.server_close()


if __name__ == "__main__":
    unittest.main(verbosity=2)


def _ok_answers():
    return {"remote": "vpn", "password": "yes", "limit": "yes", "alarm": "yes", "night": "yes", "firmware": "yes"}


def test_modbus_forward_without_scan_is_critical():
    # Ohne Netz-Scan war eine Freigabe auf Modbus (502) nur „mittel“.
    from kuehlcheck.assess import assess
    router = {"mappings": [{"internal_ip": "192.168.1.50", "internal_port": 502, "external_port": 502,
                            "protocol": "TCP", "description": "wartung"}]}
    r = assess(_ok_answers(), scan=None, router=router)
    assert r["ampel"] == "rot" and r["exposed"] == 1


def test_vpn_description_does_not_hide_controller_port():
    # Beschreibung „OpenVPN“ auf TCP 8080 wurde früher als harmloses VPN ignoriert.
    from kuehlcheck.assess import assess, is_vpn_mapping
    fake = {"internal_ip": "192.168.1.60", "internal_port": 8080, "external_port": 8080,
            "protocol": "TCP", "description": "OpenVPN"}
    real = {"internal_ip": "192.168.1.2", "internal_port": 41641, "external_port": 41641,
            "protocol": "UDP", "description": "Tailscale"}
    assert not is_vpn_mapping(fake) and is_vpn_mapping(real)
    r = assess(_ok_answers(), router={"mappings": [fake, real]})
    assert any("192.168.1.60:8080" in f["detail"] for f in r["findings"])
    assert not any("41641" in f["detail"] for f in r["findings"])


def test_router_check_reminds_manual_forwardings():
    from kuehlcheck.assess import assess
    r = assess(_ok_answers(), router={"mappings": []})
    assert r["ampel"] == "gruen" and "router_manual" in r["measures"]
