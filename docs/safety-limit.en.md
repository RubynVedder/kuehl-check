# Hard safety limit for cold rooms

*Template for operators and contractors. Cooling Check by Rubyn AI*

## Why software alone is not enough

Refrigeration controllers have their own limits, such as maximum defrost time or an over-temperature alarm. But these values live **in the same controller an attacker takes over**, and they can be changed through the same web interface. According to reports, this is exactly what was exploited in the autumn 2026 attacks: the controller was ordered to "defrost" remotely, and it obeyed.

A **hard safety limit** sits *next to* the controller, in the heater circuit, and is connected to no network.

## Principle

```
  Controller (defrost output) ──► [timer relay max. t] ──► [safety thermostat, NC] ──► defrost heater contactor
                                                              ▲
                                              own room sensor (not the controller's sensor)
```

| Component | Task | Guide value |
|---|---|---|
| **Safety thermostat** per cold room (DIN rail, own sensor) | cuts the defrost heater when the room gets too warm; fail-safe: sensor break = heater off; reset on site only | chilled 12 °C · frozen −10 °C |
| **Defrost timer relay** | ends every defrost after a fixed time, even if the controller says "continue" | manufacturer value + 10 % |
| **Signal contact** | reports tripping to an independent alarm (SMS/app) | – |

Result: even if an attacker fully takes over the controller, they cannot keep the heater on. The room stays in the safe range, and you are alerted.

## Important

- Design and installation **only by a qualified electrical or refrigeration contractor** (e.g. EN 378, IEC 60204, manufacturer requirements, warranty).
- Guide values are suggestions and must match the system, the goods (e.g. GDP 2–8 °C for medicines) and the defrost type.
- Compressor setpoints can also be manipulated. For particularly sensitive goods (medicines, blood products), also install an **independent temperature logger with alarm**.
- Cooling Check automatically creates a ready-made **letter to your contractor** in the report.

## Always also

1. Delete router port forwardings to the controller and switch off UPnP.
2. Change default passwords.
3. Remote maintenance via VPN only.
