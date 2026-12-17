"""Wiring data of the electronics box: parts, terminals and connections. The guide board and the lid labels read it,
so the text on the lid cannot drift from the wiring page."""

import re


def _part(kind: str, name: str, sub: str, at: tuple, size: tuple, **ports) -> dict:
    return {"kind": kind, "name": name, "sub": sub, "at": list(at), "size": list(size), "ports": ports}


def _wire(no: str, a: str, b: str, color: str, **extra: str) -> dict[str, str]:
    return {"no": no, "a": a, "b": b, "color": color, **{k: v for k, v in extra.items() if v}}


# Electronics box wiring, not to scale. Sockets (GX12, 3-pin for the sensor, 2-pin for the motor): P = plug
# pin outside, S = solder cup of the same pin inside.
WIRING_PARTS = {
    "B1": _part("sensor", "B1 sensor, NPN NC", "", (620, 20), (150, 60), bottom=["BN", "BU", "BK"]),
    "M1": _part("box", "M1 motor, 12 V", "", (810, 20), (120, 60), bottom=["+", "-"]),
    "X2": _part("socket", "X2 sensor socket", "", (620, 220), (150, 60), top=["P1", "P2", "P3"], bottom=["S1", "S2", "S3"]),
    "X1": _part("socket", "X1 motor socket", "", (810, 220), (120, 60), top=["P1", "P2"], bottom=["S1", "S2"]),
    "Q1": _part("box", "Q1 power switch", "front face", (70, 220), (100, 60), right=["COM", "ON"]),
    "J1": _part("box", "J1 12 V in", "DC jack, centre pin +, front face", (70, 440), (100, 70), right=["+", "-"]),
    "F1": _part("box", "F1 fuse", "1 A time-lag, 1240 winding only, see BOM", (200, 330), (90, 50), left=["1"], right=["2"]),
    "D1": _part("diode", "D1 reverse polarity diode", "Schottky, series", (330, 330), (110, 50), left=["A"], right=["K"]),
    "D2": _part("diode", "D2 flyback diode", "across the motor line, after the relay", (810, 420), (110, 50), top=["A", "K"]),
    "XP": _part("join", "XP +12 V", "", (230, 240), (150, 30), bottom=["1", "2", "3", "4"]),
    "XN": _part("join", "XN 0 V", "", (420, 240), (150, 30), bottom=["1", "2", "3", "4"]),
    "U1": _part("box", "U1 PWM controller", "knob in the front face", (260, 420), (130, 110), left=["V+", "V-"], right=["M+", "M-"]),
    "K1": _part("box", "K1 timer relay", "DROK 200391, mode P8, OP 0.5 s", (580, 420), (150, 110), left=["VCC", "GND", "IN"], right=["OUT1", "OUT2"]),
}

# (step id, title, note, [connection dicts])
WIRING_STEPS = [
    ("A", "Power in", "Unplug the 12 V supply before you touch a terminal. Fit the fuse last. Use 0.75 mm² wire for the 12 V "
     "lines. J1 has three lugs: with an unpowered plug in the jack, find the sleeve lug (-) with a meter, it has continuity to "
     "the plug barrel; the third lug is a switch spring and stays free. D1 sits inline: solder its anode to the fuse holder "
     "lead (wire 3) and a short red wire to its cathode (wire 4). Check that the diode band (cathode) points away from the "
     "fuse, then shrink the tube over both joints and the diode body; a reversed supply then reaches nothing behind it.",
     [_wire("1", "J1:+", "Q1:COM", "RD", size="0.75 mm²"),
      _wire("2", "Q1:ON", "F1:1", "RD", size="0.75 mm²"),
      _wire("3", "F1:2", "D1:A", "RD", size="0.75 mm²"),
      _wire("4", "D1:K", "XP:1", "RD", size="0.75 mm²"),
      _wire("5", "J1:-", "XN:1", "BK", size="0.75 mm²")]),
    ("B", "PWM controller", "Turn the knob to the lowest setting before the first power-up.",
     [_wire("6", "XP:2", "U1:V+", "RD", size="0.75 mm²"),
      _wire("7", "XN:2", "U1:V-", "BK", size="0.75 mm²")]),
    ("C", "Timer relay supply", "Set the module to mode P8 and OP to 0.5 s: in the OP setting, press the pause button "
     "until the display shows the 0.1 s unit (XXX.X), then set 000.5. In the 1 s unit a 5 is 5 s. 0.5 s is longer than "
     "one falling case covers the sensor (about 0.1 s), shorter than the free drop path above the sensor takes to fill. "
     "0.34 mm² wire with ferrules. IN is the low-level trigger pin of the module's 3-pin header, not a screw terminal: "
     "wire 12 is that wire of the 3-pin lead. In mode P8 the module's button counts as a trigger and starts the motor.",
     [_wire("8", "XP:3", "K1:VCC", "RD", size="0.34 mm²"),
      _wire("9", "XN:3", "K1:GND", "BK", size="0.34 mm²")]),
    ("D", "Sensor socket", "The sensor output pulls the relay input to 0 V while no brass is in front of it. "
     "Check the sensor type first (Wiring page, section 'Check the sensor on delivery'), then test it at the relay input "
     "(Wiring page, section 'First power-up, before the plate and the cap go on', step 2). 0.34 mm² wire. Slide 3 mm heat shrink "
     "over each wire before you solder it, and shrink it over the cup only after the first power-up: the sensor test "
     "reads cups 3 and 2.",
     [_wire("10", "XP:4", "X2:S1", "BN", size="0.34 mm²"),
      _wire("11", "XN:4", "X2:S2", "BU", size="0.34 mm²"),
      _wire("12", "X2:S3", "K1:IN", "BK", size="0.34 mm²")]),
    ("E", "Motor line", "The motor runs only while the relay holds. Use 0.34 mm² wire: the GX12 solder cups take nothing "
     "thicker. The flyback diode D2 sits at K1, after the relay contact and across the motor line, so the lid opens on "
     "wires only. Shorten its cathode (band) lead, sleeve it in 3 mm heat shrink up to the bare end and clamp that end in K1 "
     "OUT2 beside the motor + wire. Solder its anode lead to a black 0.34 mm² wire as long as wire 13 (wire 17), 3 mm "
     "heat shrink over the lead and the joint, and a ferrule on the other end in U1 M- beside the motor - wire. The cap "
     "thread follows the plate direction, so the motor turns one way only: set `case_plate.direction` in the "
     "configuration and print the drive ring and the cap, and the body with a wiper, as a matching set. Fix a wrong direction at the motor terminals only (Wiring page, "
     "section 'First power-up, before the plate and the cap go on', step 1), never here or at the plugs.",
     [_wire("13", "U1:M+", "K1:OUT1", "RD", size="0.34 mm²"),
      _wire("14", "K1:OUT2", "X1:S1", "RD", size="0.34 mm²"),
      _wire("15", "U1:M-", "X1:S2", "BK", size="0.34 mm²"),
      _wire("16", "D2:K", "K1:OUT2", "RD"),
      _wire("17", "D2:A", "U1:M-", "BK", size="0.34 mm²")]),
    ("F", "Plugs", "Solder the sensor cable and the motor cable to the plugs: brown, blue, black to pins 1, 2, 3; "
     "motor + to pin 1. The motor cable is a round two-core 0.34 mm² cable of at most 5 mm across, the GX12 cable entry. "
     "Run the sensor cable apart from the motor cable down the stand, or cross it at right angles.",
     [_wire("18", "B1:BN", "X2:P1", "BN", cable="Sensor cable"),
      _wire("19", "B1:BU", "X2:P2", "BU", cable="Sensor cable"),
      _wire("20", "B1:BK", "X2:P3", "BK", cable="Sensor cable"),
      _wire("21", "M1:+", "X1:P1", "RD", cable="Motor cable", size="2 x 0.34 mm²"),
      _wire("22", "M1:-", "X1:P2", "BK", cable="Motor cable", size="2 x 0.34 mm²")]),
]


def plug_pins() -> dict[str, list[tuple[str, str]]]:
    """(pin number, what the plug carries there) of each socket, from the plug step: {"X2": [("1", "BN"), ...]}."""
    pins: dict[str, list[tuple[str, str]]] = {}
    for step, _, _, wires in WIRING_STEPS:
        if step != "F":
            continue
        for wire in wires:
            a, b = wire["a"], wire["b"]
            for socket, other in ((a, b), (b, a)):
                ref, pin = socket.split(":")
                if WIRING_PARTS[ref]["kind"] == "socket" and pin.startswith("P"):
                    pins.setdefault(ref, []).append((pin[1:], other.split(":")[1]))
    return {ref: sorted(rows) for ref, rows in pins.items()}


def centre_polarity(ref: str) -> str:
    """Polarity of the centre pin of a jack, from the part description: "+" or "-"."""
    sign = re.search(r"centre pin ([+-])", WIRING_PARTS[ref]["sub"])
    if not sign:
        raise ValueError(f"{ref} has no centre pin polarity in its description")
    return sign.group(1)
