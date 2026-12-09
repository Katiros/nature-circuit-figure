"""Mixed-signal timing with shared time coordinates and independent lanes."""

from bisect import bisect_right
from dataclasses import dataclass
from math import expm1

from vector import GUIDE, INK, MUTED


@dataclass(frozen=True)
class Segment:
    end: float
    target: float
    shape: str = "linear"
    tau: float | None = None


def piecewise(start, initial, *segments, samples=42):
    """Sample endpoints, linear/held sections and endpoint-normalized RC responses."""
    if samples < 2:
        raise ValueError("Use at least two samples per curved segment")
    points = [(start, initial)]
    value = initial
    for segment in segments:
        duration = segment.end - start
        if duration <= 0:
            raise ValueError("Piecewise endpoints must increase")
        if segment.shape == "hold":
            if segment.target != value:
                raise ValueError("A held segment must preserve its starting value")
            points.append((segment.end, value))
        elif segment.shape == "linear":
            points.append((segment.end, segment.target))
        elif segment.shape == "exp":
            if segment.tau is None or segment.tau <= 0:
                raise ValueError("An exponential segment requires a positive tau")
            gain = -expm1(-duration / segment.tau)
            for index in range(1, samples + 1):
                elapsed = duration * index / samples
                fraction = -expm1(-elapsed / segment.tau) / gain
                points.append((start + elapsed, value + (segment.target - value) * fraction))
        else:
            raise ValueError(f"Unsupported segment shape {segment.shape!r}")
        start, value = segment.end, segment.target
    return points


class Timing:
    def __init__(self, figure, left, right, top, bottom, start, stop):
        if not (right > left and bottom > top and stop > start):
            raise ValueError("Timing bounds and time domain must increase")
        self.svg, self.left, self.right = figure, left, right
        self.top, self.bottom, self.start, self.stop = top, bottom, start, stop

    def x(self, time):
        if not self.start <= time <= self.stop:
            raise ValueError(f"Time {time:g} lies outside the frame")
        return self.left + (time - self.start) / (self.stop - self.start) * (self.right - self.left)

    def phase(self, start, end, label, fill, *, color=INK):
        left, right = self.x(start), self.x(end)
        if left >= right:
            raise ValueError("Phase end must follow its start")
        self.svg.rect(left, self.top, right - left, self.bottom - self.top, fill=fill, opacity=0.82)
        self.svg.line((left, self.top), (right, self.top), stroke=color, width=0.75)
        self.svg.text((left + right) / 2, self.top + 11, label, size=6.5,
                      anchor="middle", fill=color, weight="bold")

    def guide(self, time, *, top=None, bottom=None):
        x = self.x(time)
        self.svg.line((x, self.top + 16 if top is None else top), (x, self.bottom if bottom is None else bottom),
                      stroke=GUIDE, width=0.55, dash="2 2.8")

    def window(self, start, end, top, bottom, *, fill, opacity=0.35):
        left, right = self.x(start), self.x(end)
        if not (left < right and self.top <= top < bottom <= self.bottom):
            raise ValueError("Window must fit inside the timing frame")
        self.svg.rect(left, top, right - left, bottom - top, fill=fill, opacity=opacity)

    def separator(self, y):
        self.svg.line((self.left, y), (self.right, y), stroke="#ACB8C2", width=0.55)

    def label(self, y, text):
        self.svg.text(self.left - 9, y, text, anchor="end", size=6.6)

    def digital(self, label, low_y, high_y, initial, changes, *, edge=0.14, color=INK,
                high_fill=None):
        if initial not in (0, 1) or edge <= 0 or low_y <= high_y:
            raise ValueError("Digital lanes require binary levels and a positive edge duration")
        self.label((low_y + high_y) / 2 + 2.2, label)
        points, level, previous = [(self.start, initial)], initial, self.start
        for time, next_level in changes:
            start, end = time - edge / 2, time + edge / 2
            if start < previous or end > self.stop or next_level not in (0, 1) or next_level == level:
                raise ValueError("Digital transitions must toggle and fit the time domain without overlapping")
            points.extend([(start, level), (end, next_level)])
            level, previous = next_level, end
        points.append((self.stop, level))
        if high_fill:
            for rise in range(0 if initial else 2, len(points) - 1, 4):
                fall = rise + 1
                left = points[max(0, rise - 1)][0]
                right = points[min(fall + 1, len(points) - 1)][0]
                self.svg.poly([(self.x(left), low_y), (self.x(points[rise][0]), high_y),
                               (self.x(points[fall][0]), high_y), (self.x(right), low_y)],
                              fill=high_fill, fill_opacity=0.82, stroke="none", close=True)
        self.analog(points, low_y, high_y, color=color, width=1.0)

    def analog(self, points, low_y, high_y, *, label=None, color=INK, width=1.25,
               dash=None, limits=(0, 1)):
        minimum, maximum = limits
        points = list(points)
        if not points or minimum >= maximum or low_y <= high_y:
            raise ValueError("An analog lane requires samples and increasing limits")
        if any(a[0] > b[0] for a, b in zip(points, points[1:])):
            raise ValueError("Analog sample times must be ordered")
        if any(not minimum <= value <= maximum for _, value in points):
            raise ValueError("Analog values must lie inside lane limits")
        if label:
            self.label((low_y + high_y) / 2 + 2.2, label)
        plotted = [(self.x(t), high_y + (low_y - high_y) * (maximum - v) / (maximum - minimum))
                   for t, v in points]
        self.svg.poly(plotted, stroke=color, width=width, dash=dash)

    def difference_band(self, first, second, start, end, low_y, high_y, *, fill,
                        limits=(0, 1), at=None):
        """Shade a region between sampled traces and return arrow endpoints at a chosen time."""
        minimum, maximum = limits
        if not start < end or not low_y > high_y or not minimum < maximum:
            raise ValueError("Band intervals and lane limits must increase")
        at = end if at is None else at
        if not start <= at <= end:
            raise ValueError("Difference annotation must fall inside the band interval")
        time_grid = sorted({start, end, at, *(t for t, _ in first if start < t < end),
                            *(t for t, _ in second if start < t < end)})

        def project(trace):
            times, values = zip(*trace)
            if times[0] > start or times[-1] < end or any(a >= b for a, b in zip(times, times[1:])):
                raise ValueError("Band traces must cover the interval with strictly increasing samples")
            coordinates = []
            for time in time_grid:
                index = min(bisect_right(times, time) - 1, len(times) - 2)
                ratio = (time - times[index]) / (times[index + 1] - times[index])
                value = values[index] + ratio * (values[index + 1] - values[index])
                y = low_y - (low_y - high_y) * (value - minimum) / (maximum - minimum)
                coordinates.append((self.x(time), y))
            return coordinates

        upper, lower = project(first), project(second)
        self.svg.poly(upper + list(reversed(lower)), stroke="none", fill=fill, close=True)
        index = time_grid.index(at)
        return upper[index][1], lower[index][1]

    def interval(self, start, end, y, label, *, color=MUTED):
        x0, x1 = self.x(start), self.x(end)
        self.svg.arrow((x0, y), (x1, y), both=True, stroke=color)
        self.svg.text((x0 + x1) / 2, y - 4, label, anchor="middle", size=6.4, fill=color)

    def difference(self, time, y0, y1, label, *, color=MUTED):
        x = self.x(time)
        self.svg.arrow((x, y0), (x, y1), both=True, stroke=color)
        self.svg.text(x + 4.7, (y0 + y1) / 2 + 1.9, label, size=6.2, fill=color)

    def axis(self, y, *, label="Time", ticks=()):
        self.svg.arrow((self.left, y), (self.right, y), stroke=MUTED, width=0.65)
        if not ticks:
            self.svg.text(self.right, y + 10, label, anchor="end", fill=MUTED, size=6)
            return
        for time, value in ticks:
            x = self.x(time)
            self.svg.line((x, y), (x, y + 3), stroke=MUTED, width=0.55)
            self.svg.text(x, y + 10, value, anchor="middle", fill=MUTED, size=5.7)
        self.svg.text((self.left + self.right) / 2, y + 21, label, anchor="middle", fill=MUTED, size=6)

