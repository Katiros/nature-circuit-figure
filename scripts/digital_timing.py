"""Clocked logic and multi-bit buses on a shared, cycle-aligned frame."""

from dataclasses import dataclass
from math import isfinite

from timing import Timing
from vector import INK, MUTED, PALE_TEAL, PALE_VIOLET, measure


BUS_STYLES = {
    "command": ("#EAF0F6", "#66819A"),
    "address": (PALE_TEAL, "#628C85"),
    "write": ("#F8EFE4", "#9C7D59"),
    "read": (PALE_VIOLET, "#82749C"),
}
UNKNOWN_STROKE = "#ABB6BE"
HIGH_Z_STROKE = "#8996A1"
DEFAULT_EDGE = 0.024


@dataclass(frozen=True)
class BusSegment:
    """A state from the previous endpoint (or frame start) to end."""

    end: float
    label: str | None = None
    state: str = "valid"


class DigitalTiming(Timing):
    def band(self, start, end, label, fill, *, color=INK, height=14):
        """Draw a compact phase strip above the cycle numbers."""
        left, right = self.x(start), self.x(end)
        if left >= right or height <= 0:
            raise ValueError("A phase strip needs positive width and height")
        self.svg.rect(left, self.top, right - left, height, fill=fill)
        self.svg.line((left, self.top), (right, self.top), stroke=color, width=0.72)
        self.svg.text((left + right) / 2, self.top + height / 2 + 2.2, label,
                      size=6.5, anchor="middle", fill=color, weight="bold")

    def clock(self, first, cycles, low_y, high_y, *, period=1, duty=0.5, edge=DEFAULT_EDGE,
              label="CLK", numbers_y=None, rising_arrows=False, color=INK):
        """Draw clock cycles, with labels and guides at each rising-edge midpoint."""
        if (not isinstance(cycles, int) or cycles < 1 or not isfinite(period)
                or not 0 < duty < 1 or not 0 < edge < period * min(duty, 1 - duty)):
            raise ValueError("Use a positive cycle count and non-overlapping clock edges")
        rises = [first + i * period for i in range(cycles)]
        if rises[0] - edge / 2 < self.start or rises[-1] + duty * period + edge / 2 > self.stop:
            raise ValueError("Leave space in the frame for the first rise and last fall")
        numbers_y = high_y - 8 if numbers_y is None else numbers_y
        if not self.top <= numbers_y < high_y < low_y <= self.bottom:
            raise ValueError("Place cycle numbers above the clock within the timing frame")

        changes = []
        for i, rise in enumerate(rises):
            x = self.x(rise)
            self.svg.line((x, numbers_y + 3.8), (x, self.bottom),
                          stroke="#CCD5DE", width=0.48, dash="1.35 2.4")
            self.svg.text(x, numbers_y, f"T{i}", size=5.9, anchor="middle", fill=MUTED)
            changes.extend(((rise, 1), (rise + duty * period, 0)))
        self.digital(label, low_y, high_y, 0, changes, edge=edge, color=color)
        if rising_arrows:
            for rise in rises:
                x = self.x(rise)
                self.svg.arrow((x, low_y + 5), (x, low_y + 0.9), stroke=color, width=0.58, size=1.8)

    def digital(self, label, low_y, high_y, initial, changes, *, edge=DEFAULT_EDGE,
                color=INK, high_fill=None):
        """Draw single-bit logic with short transitions centered on each event."""
        super().digital(label, low_y, high_y, initial, changes, edge=edge,
                        color=color, high_fill=high_fill)

    def bus(self, label, low_y, high_y, segments, *, role="command", bevel=1.6, text_size=6.2):
        """Draw valid envelopes, hatched X states, and midline Z states."""
        if role not in BUS_STYLES:
            raise ValueError(f"Unknown bus role {role!r}")
        if not self.top <= high_y < low_y <= self.bottom or not 0 < bevel < float("inf"):
            raise ValueError("A bus needs ordered lane bounds and a positive bevel")
        if not isfinite(text_size) or text_size <= 0 or text_size > low_y - high_y:
            raise ValueError("Bus type size must fit the lane height")

        intervals = []
        left = self.left
        for segment in segments:
            right = self.right if segment.end == self.stop else self.x(segment.end)
            if right <= left or segment.state not in ("valid", "X", "Z"):
                raise ValueError("Bus endpoints must increase and states must be valid, X or Z")
            intervals.append((left, right, segment))
            left = right
        if not intervals or left != self.right:
            raise ValueError("Bus segments must cover the full timing frame")

        slopes = [min(bevel, (right - left) / 4) for left, right, _ in intervals]
        boundaries = [0, *(min(a, b) for a, b in zip(slopes, slopes[1:])), 0]
        cells = []
        for (left, right, segment), left_slope, right_slope in zip(intervals, boundaries, boundaries[1:]):
            value = segment.label
            if value is None:
                value = "" if segment.state == "valid" else segment.state
            left_shoulder = left + left_slope
            right_shoulder = right - right_slope
            width = measure(value, text_size, "normal") if value else 0
            inset = 0 if segment.state == "Z" else max(left_slope, right_slope)
            if value and width + 4 + 2 * inset > right - left:
                raise ValueError(f"Bus label {value!r} does not fit in {label!r}")
            cells.append((left, right, left_shoulder, right_shoulder, value, width, segment.state))

        middle = (high_y + low_y) / 2
        self.label(middle + 2.2, label)
        valid_fill, valid_stroke = BUS_STYLES[role]
        for left, right, left_shoulder, right_shoulder, value, width, state in cells:
            center = (left + right) / 2
            if state == "Z":
                pieces = [(left, center - width / 2 - 2), (center + width / 2 + 2, right)] if value else [(left, right)]
                for begin, end in pieces:
                    self.svg.line((begin, middle), (end, middle), stroke=HIGH_Z_STROKE, width=0.7)
            else:
                fill, stroke = (self._unknown_fill(), UNKNOWN_STROKE) if state == "X" else (valid_fill, valid_stroke)
                points = [(left_shoulder, high_y), (right_shoulder, high_y)]
                if right_shoulder < right:
                    points.append((right, middle))
                points.extend(((right_shoulder, low_y), (left_shoulder, low_y)))
                if left_shoulder > left:
                    points.append((left, middle))
                self.svg.poly(points, stroke=stroke, fill=fill, fill_opacity=0.82, width=0.72, close=True)
            if value:
                self.svg.text(center, middle + text_size * 0.35, value, anchor="middle",
                              size=text_size, fill=INK if state == "valid" else MUTED)

    def dependency(self, start, start_y, end, end_y, *, color=MUTED):
        """Draw an optional dashed cause-to-effect arrow between lane coordinates."""
        if end < start or not (self.top <= start_y <= self.bottom and self.top <= end_y <= self.bottom):
            raise ValueError("A dependency must point forward in time within the timing frame")
        self.svg.arrow((self.x(start), start_y), (self.x(end), end_y), stroke=color,
                       width=0.62, size=2.8, dash="1.6 2")

    def _unknown_fill(self):
        if not hasattr(self, "_hatch"):
            self._hatch = f"bus-unknown-{len(self.svg.items)}"
            self.svg.items.append("<defs>")
            self.svg.add("pattern", {"id": self._hatch, "patternUnits": "userSpaceOnUse",
                                      "width": 3.2, "height": 3.2, "patternTransform": "rotate(45)"},
                         '<rect width="3.2" height="3.2" fill="#F6F8FA"/>'
                         '<path d="M 0,0 V 3.2" stroke="#DCE3E9" stroke-width="0.62"/>')
            self.svg.items.append("</defs>")
        return f"url(#{self._hatch})"
