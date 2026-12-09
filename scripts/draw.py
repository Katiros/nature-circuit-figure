"""CLI for bundled examples or a local Python figure specification."""

import argparse
from html import escape
from pathlib import Path
from runpy import run_path

from examples import EXAMPLES
from export import export
from vector import Figure


def preview(directory):
    summaries = [
        ("IGZO 2T0C cell and array", "A storage cell and its 2 × 2 array interconnect."),
        ("2T0C write and read sequence", "Digital controls, storage-node response and bitline development."),
        ("Charge integration and voltage sensing", "A CSA–VSA architecture alongside its readout transients."),
        ("2T0C memory interface burst timing", "Clock-aligned commands, addresses and four-beat write and read bursts."),
        ("CMOS MOSFET symbols", "A CMOS inverter with vertical, horizontal and mirrored NMOS and PMOS symbols."),
    ]
    cards = []
    for (stem, _), (title, summary) in zip(EXAMPLES.items(), summaries):
        cards.append(f"""
<article>
  <header><h2>{escape(title)}</h2><p>{escape(summary)}</p></header>
  <a class="art" href="{stem}.svg"><img src="{stem}.svg" alt="{escape(summary)}"></a>
  <footer><a href="{stem}.svg">Editable SVG</a><a href="{stem}.png">300 DPI PNG</a></footer>
</article>""")
    html = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Circuit and timing figures</title>
<style>
:root{font-family:Arial,Helvetica,sans-serif;color:#202d39;background:#eef2f5}
*{box-sizing:border-box} body{margin:0}
main{max-width:1140px;margin:auto;padding:38px 24px 46px}
h1{font-size:clamp(24px,4vw,37px);letter-spacing:-.035em;margin:0 0 22px}
article{background:white;border:1px solid #d4dee5;margin-bottom:16px;border-radius:6px;overflow:hidden}
article header{padding:17px 22px 10px} h2{font-size:17px;margin:0 0 5px}
p{font-size:13px;line-height:1.4;color:#526473;margin:0}
.art{display:block;padding:4px 18px}.art img{display:block;width:100%;height:auto}
footer{display:flex;gap:18px;border-top:1px solid #e1e7eb;padding:10px 22px;font-size:12px}
footer a{color:#17628e;text-underline-offset:2px}
</style>
<main><h1>Circuit and timing figures</h1>""" + "".join(cards) + "</main></html>\n"
    (directory / "preview.html").write_text(html, encoding="utf-8")


def options(parser):
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--width-mm", type=float, help="Override export width, scaling all artwork proportionally")
    parser.add_argument("--svg-only", action="store_true", help="Skip PNG export")
    parser.add_argument("--pdf", action="store_true", help="Also export vector PDF")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    demos = modes.add_parser("examples", help="Render the bundled reference figures and HTML preview")
    demos.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "examples")
    demos.add_argument("--only", choices=list(EXAMPLES))
    options(demos)
    custom = modes.add_parser("render", help="Render a local Python file exporting build() -> Figure")
    custom.add_argument("spec", type=Path)
    custom.add_argument("--out", type=Path, required=True, help="Output stem")
    options(custom)
    args = parser.parse_args(argv)
    formats = dict(dpi=args.dpi, png=not args.svg_only, pdf=args.pdf, width_mm=args.width_mm)
    if args.mode == "examples":
        for stem, build in EXAMPLES.items():
            if not args.only or args.only == stem:
                export(build(), args.out / stem, **formats)
                print(args.out / stem)
        if not args.only and not args.svg_only and args.dpi == 300:
            preview(args.out)
    else:
        namespace = run_path(str(args.spec))
        build = namespace.get("build")
        if not callable(build):
            parser.error("The specification must define build()")
        figure = build()
        if not isinstance(figure, Figure):
            parser.error("build() must return a vector.Figure")
        export(figure, args.out, **formats)
        print(args.out)


if __name__ == "__main__":
    main()

