"""Circuit symbols, pin coordinates and orthogonal routing in SVG points."""

from math import isclose

from vector import INK, WHITE, number, quantity


class Circuit:
    def __init__(self, figure):
        self.svg = figure

    def wire(self, *points, stroke=INK, width=0.8, dash=None):
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            if not (isclose(ax, bx) or isclose(ay, by)):
                raise ValueError(f"Non-orthogonal wire segment: {(ax, ay)} to {(bx, by)}")
        self.svg.poly(points, stroke=stroke, width=width, dash=dash)

    def node(self, point, *, color=INK):
        self.svg.dot(*point, fill=color)

    def bridge(self, x, y, radius=3.2, *, backdrop=WHITE, stroke=INK):
        """Draw a horizontal jump over an existing vertical wire."""
        self.svg.line((x - radius, y), (x + radius, y), stroke=backdrop, width=2.5)
        control = number(radius * 0.55)
        path = (f"M {number(x-radius)},{number(y)} "
                f"c 0,-{control} {number(radius*0.45)},-{number(radius)} {number(radius)},-{number(radius)} "
                f"s {number(radius)},{number(radius*0.45)} {number(radius)},{number(radius)}")
        self.svg.path(path, [(x - radius, y), (x, y - radius), (x + radius, y)], stroke=stroke)

    def ground(self, x, y, *, color=INK):
        self.wire((x, y), (x, y + 4), stroke=color)
        for i, half in enumerate((4.1, 2.6, 1.1)):
            yy = y + 4 + i * 1.7
            self.wire((x - half, yy), (x + half, yy), stroke=color)

    def supply(self, x, y, label=None):
        self.wire((x, y), (x, y - 5))
        self.wire((x - 4, y - 5), (x + 4, y - 5))
        self.svg.text(x, y - 9, label or quantity("V", "DD"), anchor="middle")

    def mos(self, x, y, kind="nmos", *, rotation=0, mirror=False, scale=1.0, color=INK, width=0.8):
        """Return d, s and g. Mirror across the d–s axis before clockwise rotation."""
        if kind not in ("nmos", "pmos", "igzo"):
            raise ValueError(f"Unknown transistor type {kind!r}")
        if rotation not in (0, 90, 180, 270) or scale <= 0:
            raise ValueError("Use quarter-turn rotations and a positive scale")
        matrices = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}
        cosine, sine = matrices[rotation]
        gate_side = -1 if mirror else 1

        def p(a, b):
            a *= gate_side
            return x + scale * (a * cosine - b * sine), y + scale * (a * sine + b * cosine)

        terminal = 19
        channel_x, channel_half = -5.4, 9.45
        gate_x, gate_half, gate_pin = -9.9, 9.2, -20
        bracket = [(0, -terminal), (0, -channel_half), (channel_x, -channel_half),
                   (channel_x, channel_half), (0, channel_half), (0, terminal)]
        self.svg.poly([p(*point) for point in bracket], stroke=color, width=width, linejoin="miter")
        self.svg.line(p(gate_x, -gate_half), p(gate_x, gate_half), stroke=color, width=width)
        gate_lead_end = gate_x
        if kind == "pmos":
            bubble_radius = 2.5
            self.svg.dot(*p(gate_x - bubble_radius, 0), bubble_radius * scale,
                         fill="none", stroke=color, width=width)
            gate_lead_end -= 2 * bubble_radius
        self.svg.line(p(gate_pin, 0), p(gate_lead_end, 0), stroke=color, width=width)
        return {"d": p(0, -terminal), "s": p(0, terminal), "g": p(gate_pin, 0)}

    def passive(self, x, y, kind, *, horizontal=False, color=INK, dashed=False):
        """Draw a centred two-terminal component and return its pin pair."""
        if kind not in ("capacitor", "resistor", "current", "switch"):
            raise ValueError(f"Unknown passive type {kind!r}")

        def p(a, b):
            return (x + b, y + a) if horizontal else (x + a, y + b)

        def segment(*points, dash=None):
            self.wire(*(p(*point) for point in points), stroke=color, dash=dash)

        stop = {"capacitor": 1.9, "resistor": 7, "current": 6, "switch": 5}[kind]
        segment((0, -12), (0, -stop))
        segment((0, stop), (0, 12))
        if kind == "capacitor":
            for yy in (-stop, stop):
                segment((-5.7, yy), (5.7, yy), dash="1.4 1.2" if dashed else None)
        elif kind == "resistor":
            self.svg.poly([p(*q) for q in [(-2.6, -7), (2.6, -7), (2.6, 7), (-2.6, 7)]],
                          stroke=color, close=True)
        elif kind == "current":
            self.svg.dot(x, y, stop, fill=WHITE, stroke=color)
            self.svg.arrow(p(0, -3.4), p(0, 3.4), size=2.1, stroke=color)
        else:
            self.svg.line(p(0, -5), p(-4.4, 4.3), stroke=color)
            for yy in (-5, 5):
                self.svg.dot(*p(0, yy), radius=0.9, fill=WHITE, stroke=color)
        return p(0, -12), p(0, 12)

    def block(self, x, y, kind, *, width=38, height=38, fill=WHITE, color=INK):
        """Draw an inverter or amplifier and return named pins."""
        if kind not in ("inverter", "amplifier", "CSA", "VSA"):
            raise ValueError(f"Unknown amplifier type {kind!r}")
        self.svg.poly([(x, y - height / 2), (x + width, y), (x, y + height / 2)],
                      fill=fill, stroke=color, width=0.85, close=True)
        if kind == "inverter":
            self.svg.dot(x + width + 2, y, 2, fill=WHITE, stroke=color)
            return {"in": (x, y), "out": (x + width + 4, y)}
        pin = height / 5
        self.svg.text(x + 3.4, y - pin + 1.6, "−", size=5.4)
        self.svg.text(x + 3.4, y + pin + 1.6, "+", size=5.4)
        if kind != "amplifier":
            self.svg.text(x + 12, y + 2.2, kind, size=6.4, weight="bold")
        return {"minus": (x, y - pin), "plus": (x, y + pin),
                "out": (x + width, y), "enable": (x + width / 2, y + height / 4)}

