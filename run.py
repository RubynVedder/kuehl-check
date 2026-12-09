#!/usr/bin/env python3
"""Kühl-Check by Rubyn AI – Start.

  python run.py                 Oberfläche im Browser öffnen
  python run.py --cli           Ohne Oberfläche: Netz prüfen und Bericht schreiben
  python run.py --demo          Mit simuliertem Laden-Netz (zum Ausprobieren und Vorführen)
"""
import argparse
import json
import pathlib
import sys

BASE = pathlib.Path(getattr(sys, "_MEIPASS", pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(BASE))
from kuehlcheck import VERSION, exposure, netscan, upnp  # noqa: E402
from kuehlcheck.assess import QUESTIONS, assess  # noqa: E402
from kuehlcheck.report import build_report  # noqa: E402

DEMO_TARGETS = "127.0.0.20-127.0.0.40"


def main():
    ap = argparse.ArgumentParser(description=f"Kühl-Check {VERSION} – Sicherheits-Check für Kühl- und Kälteanlagen")
    ap.add_argument("--cli", action="store_true", help="ohne Browser-Oberfläche")
    ap.add_argument("--demo", action="store_true", help="simuliertes Laden-Netz starten und prüfen")
    ap.add_argument("--netz", help="zu prüfendes lokales Netz, z. B. 192.168.178.0/24")
    ap.add_argument("--internet", action="store_true", help="Sicht aus dem Internet prüfen (übermittelt öffentliche IP)")
    ap.add_argument("--kein-router", action="store_true", help="Router nicht nach Portfreigaben fragen")
    ap.add_argument("--igd", help="Adresse der UPnP-Beschreibung des Routers (sonst automatisch)")
    ap.add_argument("--antworten", help="JSON-Datei mit Antworten auf den Fragebogen (für --cli)")
    ap.add_argument("--warenwert", type=float, default=0)
    ap.add_argument("--betrieb", default="")
    ap.add_argument("--lang", choices=["de", "en"], default="de")
    ap.add_argument("--out", help="Bericht-Datei (HTML)")
    ap.add_argument("--port", type=int, default=0)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()

    targets, igd, ports = a.netz, a.igd, None
    if a.demo:
        sys.path.insert(0, str(BASE / "demo"))
        import mock_markt
        _, igd, ports = mock_markt.start()
        targets = targets or DEMO_TARGETS
        print("Demo: simuliertes Laden-Netz gestartet (127.0.0.21–31).")

    if not a.cli:
        from kuehlcheck.webui import serve
        serve(a.port, not a.no_browser, igd, targets, ports)
        return

    sc = netscan.scan(targets, ports, progress=lambda d, t: print(f"\r  Prüfe {d}/{t} …", end="", file=sys.stderr))
    print(file=sys.stderr)
    rt = None if a.kein_router else upnp.port_mappings(igd)
    inet = exposure.internet_view() if a.internet else None
    answers = json.loads(pathlib.Path(a.antworten).read_text()) if a.antworten else {}
    res = assess(answers, sc, rt, inet, a.warenwert)
    html = build_report(res, a.lang, a.betrieb, sc, rt, inet)
    out = pathlib.Path(a.out or f"Kuehl-Check-Bericht.html")
    out.write_text(html, encoding="utf-8")
    ampel = {"rot": "ROT", "gelb": "GELB", "gruen": "GRÜN"}[res["ampel"]]
    print(f"Ampel: {ampel} · {res['controllers']} Kältesteuerung(en) · {res['exposed']} nach außen freigegeben · {len(res['findings'])} Befunde")
    for f in res["findings"]:
        print(f"  [{f['sev'].upper():6}] {f[a.lang]}")
    print(f"Bericht: {out.resolve()}")
    if not answers:
        print("Hinweis: ohne Fragebogen (--antworten) fehlen Teile der Bewertung. IDs: " + ", ".join(q["id"] for q in QUESTIONS))


if __name__ == "__main__":
    main()
