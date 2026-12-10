---
name: nature-circuit-figure
description: Create and polish editable SVG circuit schematics, mixed-signal waveforms, pure digital clock and bus timing, and multi-panel semiconductor research figures. Use for Nature-, Nature Electronics-, or Science-inspired CMOS, IGZO memory, sense-amplifier, and analog/digital readout illustrations.
---

# Nature Circuit Figure

Use the supplied Python renderer to compose a figure from circuit pins and sampled waveforms. The default examples prioritize screen legibility with a spacious layout, restrained functional color, and editable type. For publication context and sources, read [the style guide](references/nature-science-style-guide.md).

## Workflow

1. Identify the figure's main signal path, reference nodes, switching order, and state comparison. Place adjacent panels on shared baselines and reserve an annotation gutter before routing.
2. Build a local Python specification with `build() -> Figure`. Use [examples.py](scripts/examples.py) for circuit, mixed-signal, digital bus, and side-by-side layouts. Measured traces can go directly to `Timing.analog`. Use `piecewise` for qualitative examples and label them accordingly. For clocked interfaces, put transactions and handshakes on the shared `DigitalTiming` cycle grid.
3. Render SVG and PNG, then open the PNG at its intended viewing scale. Compare both states in grayscale via solid/dashed cues, inspect subscript placement and line intersections at full resolution, and adjust the source where needed.
4. Check routing, device polarity, arrow direction, reference level, and the timing of phase boundaries against the circuit being illustrated.

## Local CLI

Run from the skill directory with Python 3.11 or newer and Pillow 10.1 or newer. Install `resvg-py>=0.5.0` for browser-free PNG export with system fonts. Edge or Chromium handles PDF export and serves as the PNG fallback when resvg-py is absent. The renderer detects standard Windows browser installations. Set `CIRCUIT_FIGURE_BROWSER` to select a browser executable. SVG export uses Python and Pillow text metrics.

```powershell
python scripts/draw.py examples
python scripts/draw.py examples --only fig2_2t0c_rw_timing --out G:/Skill/drafts --pdf
python scripts/draw.py examples --only fig4_digital_bus_timing --dpi 300
python scripts/draw.py render path/to/figure_spec.py --out path/to/figure --dpi 300
python scripts/draw.py render path/to/figure_spec.py --out path/to/submission --width-mm 180 --svg-only
```

SVG objects and text remain editable. PNG is rendered from the same SVG at its calculated final dimensions and carries actual DPI metadata. Figures 1–4 use a 244 mm export width for display. The MOSFET comparison in Fig. 5 uses 118 mm. `--width-mm` scales the entire drawing proportionally. Set the design dimensions and label sizes independently in the specification if a new layout is needed.

## Drawing API

- `vector.Figure(width_mm, height_mm, title, description, margin=5, output_width_mm=None)` uses point coordinates with y increasing downward. Use `height_mm=None` to size the bottom margin from the artwork. `panel(index, x, y, heading)` opens a translated, named SVG group with a panel letter. `quantity("V", "DD")` yields an italic symbol with an upright editable subscript. `quantity` also supports superscripts, prefixes, and suffixes.
- `circuit.Circuit(figure)` provides `mos` variants `nmos`, `pmos`, and `igzo`, plus `passive` variants `capacitor`, `resistor`, `current`, and `switch`. `block` supplies inverter, amplifier, CSA, and VSA pins. Use the returned coordinates with `wire`, `node`, `bridge`, `supply`, and `ground`. Use the Figure's `rect` for subtle functional regions.
- `timing.Timing(figure, left, right, top, bottom, start, stop)` maps time across digital and analog lanes. Draw `phase`, `window`, and `difference_band` first, then `guide`, traces, `interval` and `difference` annotations. `digital` accepts a start state and time/level transitions. `analog` accepts ordered time/value pairs and optional physical `limits`. `piecewise` generates hold, linear and endpoint-normalized exponential segments.
- Export checks label-to-label collisions and figure margins using actual font metrics on Windows. Routing checks reject diagonal wire segments. Review symbol and trace clearance visually where annotations cross complex geometry.

## MOSFET symbols

Use the compact IC-style bracket for NMOS, PMOS and IGZO. At unit scale the continuous 18.9 pt channel meets two square 5.4 pt returns, giving a 3.5:1 length-to-depth ratio. The parallel gate plate is 18.4 pt long with a 4.5 pt centerline gap to the channel. Source and drain leads extend straight along their shared axis. The default 0.8 pt stroke applies to the entire symbol. To adjust its weight, set `width` to match the adjoining wires.

The NMOS and IGZO gate lead meets the gate midpoint. The PMOS gate lead meets the outside of a 5 pt diameter hollow bubble tangent to the gate midpoint. Use color or device labels to identify IGZO. Rotate clockwise with `rotation=0, 90, 180, 270` and set `mirror=True` to reflect across the source–drain axis before rotation. Use the returned `d`, `s` and `g` coordinates for wiring.

## Pure digital timing API

Import `DigitalTiming` and `BusSegment` from [digital_timing.py](scripts/digital_timing.py). `DigitalTiming(figure, left, right, top, bottom, start, stop)` uses point coordinates for layout and one shared time domain. With cycle units, the default clock period is `1`. Give the frame a short lead-in before the first rising edge and room after the final falling edge.

| Method | Use |
| --- | --- |
| `band(start, end, label, fill, *, color=INK, height=14)` | Draw a compact phase or burst strip at `top`. Leave a separate gutter below it for latency arrows and cycle labels. |
| `clock(first, cycles, low_y, high_y, *, period=1, duty=0.5, edge=0.024, label="CLK", numbers_y=None, rising_arrows=False, color=INK)` | Draw a periodic square wave, `T0` onward, and faint vertical guides through the timing frame. A rising edge and its guide share the same midpoint. |
| `digital(label, low_y, high_y, initial, changes, *, edge=0.024, color=INK, high_fill=None)` | Draw a single-bit control from a binary start level and `(time, new_level)` pairs. Set `high_fill` to a pale color to shade the actual high-state shape. |
| `bus(label, low_y, high_y, segments, *, role="command", bevel=1.6, text_size=6.2)` | Draw bus intervals with editable centered text. Choose `command`, `address`, `write`, or `read` for the slate, teal, sand, or lilac palette. `bevel` is the horizontal width on each side of a crossing in design points. |
| `interval(start, end, y, label, *, color=MUTED)` | Draw a double-ended latency arrow. Use `quantity("t", "RCD")` for an editable subscript and anchor both arrow endpoints to their event times. |
| `dependency(start, start_y, end, end_y, *, color=MUTED)` | Draw a dashed directional arrow between two events when the open space between lanes makes the dependency clear. |

`BusSegment(end, label=None, state="valid")` extends from the preceding endpoint or frame start. Endpoints strictly increase, and the final segment ends at `stop`. Use `state="X"` for undefined values and `state="Z"` for high impedance. Both label themselves by default. Pass `label=""` for a narrow unlabeled interval. The renderer checks text width and reports labels that need more room.

Use short, nearly vertical rising and falling edges with a slight slant. The configurable `edge` specifies the full transition width in time units, centered on the event. In cycle units, the default spans 2.4% of a unit period. Keep bus crossings compact with `bevel`.

Draw the primary clock before other signals so its guide lines sit behind the lanes. Keep data labels short and preserve enough width for the bevels. Use X hatching and the Z midline to carry state information in grayscale. Check that interval endpoints, synchronous transitions, and burst boundaries share the intended clock edge. Fig. 4 illustrates a four-beat 2T0C memory interface with ACT, WR and RD commands and `RD_VALID`.

Open [the figure preview](examples/preview.html) to compare the layouts and download editable SVGs or 300 DPI PNGs.

