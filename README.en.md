# Cooling Check (Kühl-Check) by Rubyn AI

🇩🇪 [Deutsche Version](README.md)

**Free security check for refrigeration systems, built for small markets, bakeries, butchers, pharmacies, restaurants and everyone who cannot afford a security subscription.**
Runs entirely on your own computer: no account, no cloud, no extra packages to install. The interface and report are available in German and English.

![Cooling Check – result](docs/result_en.png)

⬇️ **Download:** https://github.com/RubynVedder/kuehl-check/releases/latest (Windows: `Kuehl-Check.exe` · Linux/Mac: ZIP)
🎬 **Explainer video (DE/EN):** [https://youtu.be/x_zliMrN9CY](https://youtu.be/x_zliMrN9CY)

[![Cooling Check explainer video](docs/thumb.png)](https://youtu.be/x_zliMrN9CY)

🔧 **"Hard safety limit" guide for your contractor:** [docs/safety-limit.en.md](docs/safety-limit.en.md)

## The problem

In autumn 2026, according to media reports, refrigeration systems in supermarkets, blood banks and at a pharma wholesaler in several European countries were **switched into defrost mode remotely at night**. Cooling stopped, the rooms heated up, and tons of goods spoiled. This was possible because the controllers' web servers were **openly reachable on the internet**, often still with **default passwords**. According to the German government, "anyone" could have carried it out.

Large chains have an IT department. A small shop has a refrigeration technician, a router and a lot of goods in cold storage. Cooling Check is made for these businesses.

## Three layers of protection

| Layer | What | Cost |
|---|---|---|
| **1 · Not reachable** | Cooling Check finds controllers on your network and port forwardings in your router. Then: delete the forwarding, change the password. | €0 |
| **2 · Notice early** | Independent temperature alarm to your phone, emergency card on the cabinet | approx. €30–80 |
| **3 · Hard limit** | Safety thermostat and defrost timer relay **in hardware**. A remote "heat" command has no effect, because these parts are on no network and cannot be hacked. | approx. €50–250 incl. installation |

Layer 1 closes the door the attack came through. Layer 3 limits the damage from a remote 'defrost/heat' command: the heater is cut off in hardware. It does not help against an attack that simply **switches cooling off** – that is what layer 2 (independent alarm + someone who comes at night) is for.

## What Cooling Check does

1. **Six short questions**: How does the technician access the system remotely? Is the factory password still active? Is there an alarm and a safety limit?
2. **Network check (read-only)**: It looks for refrigeration controllers on the local network (e.g. Danfoss, Copeland/Dixell, Carel, Eliwell, Wurm) and for risky services such as Telnet, FTP, Modbus or VNC.
3. **Asks the router**: It reads via UPnP which devices are reachable from the internet through port forwarding. That is exactly the pattern of the attacks. **Limit:** UPnP only shows forwardings that devices created themselves. Forwardings set up manually in the router (typical for technician remote access) are not visible this way – the report reminds you to check them in the router menu.
4. **Optional view from the internet**: It checks which ports of your connection are publicly known to be open (via ipify and Shodan InternetDB, free, only with your consent).
5. **Printable report** with these parts:
   - Traffic light and an estimate of what could spoil in one night
   - Findings and an **action plan with costs**
   - **Emergency card** for the control cabinet
   - **Ready-made letter to your contractor** for the safety limit

## Limits (stated openly)

- **Router forwardings:** via UPnP Kühl-Check only sees forwardings that devices created themselves. Manually set-up forwardings (the most common route for technician remote access) are invisible – the report reminds you to check them in the router menu.
- **Device detection:** a controller is only recognised if it shows a web interface with a vendor hint (start page, title, server header). Controllers without a web interface, behind gateways or in other segments/VLANs are not found. "No controller found" does not mean "none present".
- **Port list:** 13 typical ports are checked, not a full port scan.
- **Internet view:** Shodan InternetDB is a past snapshot, not a live external test. Behind carrier-grade NAT it does not show your connection.
- **Questionnaire:** the traffic light relies heavily on your answers. Wrong or guessed answers give a wrong result.
- **Loss estimate:** deliberately rough (fixed share 5–100 % of goods value depending on alarm/safety limit), no thermal calculation.
- **Green result** means nothing suspicious was found – not a confirmation that the system is secure.

**What it does not do:** It never logs in anywhere, never tries passwords and never changes devices or the router. It refuses public internet addresses and checks only your own network.

## Installation & start

**Windows:** download `Kuehl-Check.exe` from the [release](https://github.com/RubynVedder/kuehl-check/releases/latest) and double-click it. The browser opens by itself.

**Linux / Mac / Windows with Python (3.9 or newer):** unzip, then:

```bash
./start.sh            # Linux/Mac   (Windows: double-click start.bat)
```

**Try it first without touching your network:** this starts a simulated shop network with three controllers, a printer, a till and a router with a port forwarding:

```bash
python run.py --demo
```

**Headless (for technicians):**

```bash
python run.py --cli --lang en --netz 192.168.178.0/24 --antworten answers.json --warenwert 40000 --out report.html
python selftest.py    # self-test
```

Reports are saved in the `Kuehl-Check-Berichte` folder in your home directory.

## Disclaimer

Cooling Check gives an initial assessment and does not replace an inspection by a qualified contractor. Work on refrigeration and electrical systems belongs in the hands of a qualified contractor. Only use the network check on networks you are responsible for. Manufacturer names are used only for device detection; there is no affiliation with these manufacturers.

Related: [KRITIS-CRS](https://github.com/RubynVedder/kritis-crs) simulates how such failures cascade through critical infrastructure.

License: MIT

Ideas, concepts and implementations in collaboration with Richel Vedder.
