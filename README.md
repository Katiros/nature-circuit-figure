# Nature Circuit Figure

A skill for AI agents that draws **Nature**, **Nature Electronics**, and **Science**-inspired circuit schematics, pure digital bus timing diagrams, mixed-signal waveforms, and multi-panel semiconductor research figures.

Compose each figure in Python and export **editable SVG** with selectable text, **300 DPI PNG** with resolution metadata, and optionally **vector PDF** at a specified physical width. The renderer includes CMOS and IGZO device symbols, clock-aligned bus lanes, and sampled analog traces.

这是一个面向 AI Agent 的科研绘图技能，适用于电路原理图、纯数字总线时序、混合信号波形和多面板组合图。输出支持可编辑 SVG、300 DPI PNG 和矢量 PDF。

## Figure gallery

### Fig. 1 · IGZO 2T0C cell and array

[![IGZO 2T0C storage cell alongside its 2 × 2 array interconnect](examples/fig1_igzo_2t0c_cell_array.png)](examples/fig1_igzo_2t0c_cell_array.svg)

### Fig. 2 · 2T0C write and read timing

[![Mixed-signal timing with digital controls, storage-node response, and bitline development](examples/fig2_2t0c_rw_timing.png)](examples/fig2_2t0c_rw_timing.svg)

### Fig. 3 · Charge integration and voltage sensing

[![Multi-panel figure pairing a charge and voltage sense amplifier architecture with readout transients](examples/fig3_nature_composite_csa_vsa.png)](examples/fig3_nature_composite_csa_vsa.svg)

### Fig. 4 · Digital bus timing

[![Clock-aligned commands, addresses, and four-beat write and read bursts](examples/fig4_digital_bus_timing.png)](examples/fig4_digital_bus_timing.svg)

### Fig. 5 · CMOS device symbols

[![CMOS inverter and vertical, horizontal, and mirrored NMOS and PMOS symbols](examples/fig5_cmos_mos_showcase.png)](examples/fig5_cmos_mos_showcase.svg)

## Install

Clone the repository, then copy the entire `nature-circuit-figure` directory into the skills folder for your agent.

| Agent | Installation path |
| --- | --- |
| Agents that use `~/.agents/skills` | `~/.agents/skills/nature-circuit-figure` |
| Gemini setup using `~/.gemini/config/skills` | `~/.gemini/config/skills/nature-circuit-figure` |

```sh
git clone https://github.com/Katiros/nature-circuit-figure.git
cd nature-circuit-figure
python -m pip install "Pillow>=10.1" "resvg-py>=0.5.0"
```

Use Python 3.11 or later. PNG export uses resvg-py with local system fonts and falls back to Edge or Chromium when resvg-py is absent. Vector PDF export uses Edge or Chromium. Set `CIRCUIT_FIGURE_BROWSER` to select the browser executable.

## Quick start

Run these commands from the skill directory. The first exports all five examples as SVG and PNG. The second adds a vector PDF for the digital timing example.

```sh
python scripts/draw.py examples --out ./output
python scripts/draw.py examples --only fig4_digital_bus_timing --out ./output --dpi 300 --pdf
```

Use [the example specifications](scripts/examples.py) as a starting point for your own Python file. Define a `build()` function that returns a `Figure` and pass the file to the renderer.

```sh
python scripts/draw.py render path/to/figure_spec.py --out ./output/figure --width-mm 180 --dpi 300 --pdf
```

See [SKILL.md](SKILL.md) for the circuit and timing APIs and [the style guide](references/nature-science-style-guide.md) for figure layout and typography.
