"""Editable SVG primitives in physical points (72 pt/in)."""

from contextlib import contextmanager
from html import escape
from pathlib import Path
from string import ascii_lowercase

from PIL import ImageFont


INK = "#202D39"
MUTED = "#526473"
GUIDE = "#87949E"
BLUE = "#17628E"
ORANGE = "#A75224"
TEAL = "#007C75"
VIOLET = "#625185"
PALE_BLUE = "#EAF3F8"
PALE_ORANGE = "#FAEEE6"
PALE_TEAL = "#E9F4F1"
PALE_VIOLET = "#F1EEF7"
PALE_GRAY = "#F2F5F7"
WHITE = "#FFFFFF"


def pt(mm):
    return mm * 72 / 25.4


def number(value):
    return f"{value:.3f}".rstrip("0").rstrip(".")


def attributes(values):
    return " ".join(
        f'{key.replace("_", "-")}="{escape(number(value) if isinstance(value, (float, int)) else str(value), quote=True)}"'
        for key, value in values.items() if value is not None
    )


def font_file(style):
    fonts = Path("C:/Windows/Fonts")
    windows = {"normal": "arial.ttf", "bold": "arialbd.ttf", "italic": "ariali.ttf"}
    portable = {"normal": "LiberationSans-Regular.ttf", "bold": "LiberationSans-Bold.ttf",
                "italic": "LiberationSans-Italic.ttf"}
    candidate = fonts / windows[style]
    return str(candidate) if candidate.is_file() else portable[style]


def measure(value, size, style):
    try:
        font = ImageFont.truetype(font_file(style), round(size * 16))
    except OSError:
        font = ImageFont.load_default(size=round(size * 16))
    return font.getlength(value) / 16


def quantity(symbol, sub="", sup="", prefix="", suffix=""):
    """Editable spans for a variable with upright descriptive indices."""
    parts = [(prefix, "normal", ""), (symbol, "italic", ""),
             (sub, "normal", "sub"), (sup, "normal", "super"), (suffix, "normal", "")]
    return tuple(part for part in parts if part[0])


class Figure:
    def __init__(self, width_mm, height_mm, title, description="", margin=5, output_width_mm=None):
        if width_mm <= 0 or (height_mm is not None and height_mm <= 0) or margin < 0:
            raise ValueError("Figure dimensions must be positive and the margin nonnegative")
        self.width_mm, self.height_mm = width_mm, height_mm
        self.width = pt(width_mm)
        self.output_width_mm = output_width_mm or width_mm
        self.height = pt(height_mm) if height_mm is not None else None
        self.title, self.description, self.margin = title, description, margin
        self.items = []
        self.labels = []
        self.boxes = []
        self.offset = (0, 0)

    @contextmanager
    def group(self, name, x=0, y=0):
        attrs = attributes(dict(id=name, transform=f"translate({number(x)} {number(y)})"))
        self.items.append(f"<g {attrs}>")
        previous = self.offset
        self.offset = (previous[0] + x, previous[1] + y)
        try:
            yield
        finally:
            self.offset = previous
            self.items.append("</g>")

    @contextmanager
    def panel(self, index, x, y, heading, *, letters=ascii_lowercase):
        letter = letters[index]
        with self.group(f"panel-{letter}", x, y):
            self.text(0, 0, letter, size=8, weight="bold")
            self.text(13, 0, heading, size=7, weight="bold")
            yield

    def add(self, tag, values, content=None):
        attrs = attributes(values)
        self.items.append(f"<{tag} {attrs}/>" if content is None else f"<{tag} {attrs}>{content}</{tag}>")

    def bounds(self, points, pad=0):
        xs, ys = zip(*points)
        dx, dy = self.offset
        b = (min(xs) + dx - pad, min(ys) + dy - pad, max(xs) + dx + pad, max(ys) + dy + pad)
        self.boxes.append(b)
        return b

    def path(self, commands, points, *, stroke=INK, width=0.8, fill="none",
             dash=None, fill_opacity=None, linejoin=None):
        self.bounds(points, width / 2 if stroke != "none" else 0)
        self.add("path", dict(d=commands, stroke=stroke, stroke_width=width, fill=fill,
                              stroke_dasharray=dash, fill_opacity=fill_opacity, stroke_linejoin=linejoin))

    def poly(self, points, *, stroke=INK, width=0.8, fill="none",
             dash=None, close=False, fill_opacity=None, linejoin=None):
        points = list(points)
        trace = " ".join(f"{number(x)},{number(y)}" for x, y in points)
        self.path(f"M {trace}" + (" Z" if close else ""), points, stroke=stroke, width=width, fill=fill,
                  dash=dash, fill_opacity=fill_opacity, linejoin=linejoin)

    def line(self, a, b, **style):
        self.poly([a, b], **style)

    def rect(self, x, y, width, height, *, fill=WHITE, stroke="none", radius=0, line=0.6, opacity=None):
        self.bounds([(x, y), (x + width, y + height)], line / 2 if stroke != "none" else 0)
        self.add("rect", dict(x=x, y=y, width=width, height=height, rx=radius, fill=fill,
                              stroke=stroke, stroke_width=line, opacity=opacity))

    def dot(self, x, y, radius=1.35, *, fill=INK, stroke="none", width=0.7):
        self.bounds([(x - radius, y - radius), (x + radius, y + radius)], width / 2 if stroke != "none" else 0)
        self.add("circle", dict(cx=x, cy=y, r=radius, fill=fill, stroke=stroke, stroke_width=width))

    def text(self, x, y, value, *, size=6.5, anchor="start", fill=INK, weight="normal"):
        if anchor not in ("start", "middle", "end"):
            raise ValueError(f"Unsupported text anchor {anchor!r}")
        if isinstance(value, str):
            content = escape(value)
            label = value
            width = measure(value, size, weight)
            has_sub = has_sup = False
        else:
            spans = []
            width = 0
            for fragment, style, shift in value:
                fragment_size = size * 0.78 if shift else size
                width += measure(fragment, fragment_size, style)
                # Explicit offsets match Chromium's Arial baselines across renderers.
                baseline_shift = {"sub": -0.44 * size, "super": 0.43 * size}.get(shift, shift or None)
                attrs = attributes(dict(font_style="italic" if style == "italic" else "normal",
                                        font_weight="bold" if style == "bold" else None,
                                        font_size=fragment_size, baseline_shift=baseline_shift))
                spans.append(f"<tspan {attrs}>{escape(fragment)}</tspan>")
            content = "".join(spans)
            label = "".join(fragment for fragment, _, _ in value)
            has_sub = any(shift == "sub" for _, _, shift in value)
            has_sup = any(shift == "super" for _, _, shift in value)
        left = x - width * {"start": 0, "middle": 0.5, "end": 1}[anchor]
        box = self.bounds([(left, y - size * (1 if has_sup else 0.78)),
                           (left + width, y + size * (0.44 if has_sub else 0.2))])
        self.labels.append((label, box))
        attrs = dict(x=x, y=y, font_size=size, text_anchor=anchor, fill=fill,
                     font_weight="bold" if weight == "bold" else None,
                     font_style="italic" if weight == "italic" else None)
        attrs["xml:space"] = "preserve"
        self.add("text", attrs, content)

    def arrow(self, a, b, *, stroke=INK, width=0.7, both=False, size=3.3, dash=None):
        from math import hypot
        length = hypot(b[0] - a[0], b[1] - a[1])
        if not length:
            raise ValueError("Arrow endpoints must be distinct")
        ux, uy = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
        tip_size = min(size, length * 0.42)

        def tip(point, direction):
            x, y = point
            back = (x - direction * ux * tip_size, y - direction * uy * tip_size)
            wing = tip_size * 0.48
            self.poly([(back[0] - uy * wing, back[1] + ux * wing),
                       point, (back[0] + uy * wing, back[1] - ux * wing)],
                      stroke=stroke, width=width)
        self.line(a, b, stroke=stroke, width=width, dash=dash)
        tip(b, 1)
        if both:
            tip(a, -1)

    def validate(self):
        height = self.height or max((box[3] for box in self.boxes), default=self.margin) + self.margin
        errors = []
        for x0, y0, x1, y1 in self.boxes:
            if x0 < self.margin or y0 < self.margin or x1 > self.width - self.margin or y1 > height - self.margin + 1e-6:
                errors.append(f"Drawing enters the {self.margin:g} pt outer margin at {(x0, y0, x1, y1)}")
        for i, (first, a) in enumerate(self.labels):
            for second, b in self.labels[i + 1:]:
                if min(a[2], b[2]) - max(a[0], b[0]) > 0.4 and min(a[3], b[3]) - max(a[1], b[1]) > 0.4:
                    errors.append(f"Text overlaps: {first!r} / {second!r}")
        if errors:
            raise ValueError("\n".join(errors))
        return height

    def svg(self, width_mm=None):
        height = self.validate()
        w, h = number(self.width), number(height)
        width_mm = width_mm or self.output_width_mm
        natural_height = height * width_mm / self.width
        return "\n".join([
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{number(width_mm)}mm" height="{number(natural_height)}mm" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(self.title)}</title>',
            f'<desc id="desc">{escape(self.description)}</desc>',
            f'<rect width="{w}" height="{h}" fill="{WHITE}"/>',
            '<g font-family="Arial, Helvetica, Liberation Sans, sans-serif" stroke-linecap="round" stroke-linejoin="round">',
            *self.items, "</g>", "</svg>", "",
        ])

