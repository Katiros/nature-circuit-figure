"""Rasterize the delivered SVG through headless Chromium, with optional vector PDF."""

import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image


def browser_executable():
    candidates = [os.environ.get("CIRCUIT_FIGURE_BROWSER"),
                  shutil.which("msedge"), shutil.which("chromium"), shutil.which("chrome"),
                  shutil.which("google-chrome")]
    for folder in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
        if os.environ.get(folder):
            base = Path(os.environ[folder])
            candidates.extend([base / "Microsoft/Edge/Application/msedge.exe",
                               base / "Google/Chrome/Application/chrome.exe"])
    for path in candidates:
        if path and Path(path).is_file():
            return str(Path(path).resolve())
    raise RuntimeError("Chromium or Edge is required for PNG/PDF export. Set CIRCUIT_FIGURE_BROWSER to its executable.")


def run_browser(browser, profile, page, *flags):
    command = [browser, "--headless=new", "--disable-gpu", "--disable-extensions",
               "--no-first-run", "--no-default-browser-check", "--disable-background-networking",
               "--force-device-scale-factor=1", f"--user-data-dir={profile}", *flags, page.as_uri()]
    result = subprocess.run(command, capture_output=True, timeout=55, check=False)
    if result.returncode:
        output = result.stderr.decode(errors="replace")
        raise RuntimeError(f"Chromium export failed ({result.returncode}): {output[-1200:]}")


def export(figure, output, *, dpi=300, png=True, pdf=False, width_mm=None):
    if dpi <= 0:
        raise ValueError("DPI must be positive")
    height = figure.validate()
    width_mm = figure.output_width_mm if width_mm is None else width_mm
    if width_mm <= 0:
        raise ValueError("Output width must be positive")
    svg = figure.svg(width_mm)
    height_mm = height * width_mm / figure.width
    width_px = round(width_mm / 25.4 * dpi)
    height_px = round(height_mm / 25.4 * dpi)
    if min(width_px, height_px) < 1:
        raise ValueError("Output dimensions must occupy at least one pixel")
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    if not (png or pdf):
        output.with_suffix(".svg").write_text(svg, encoding="utf-8")
        return
    browser = browser_executable()
    with TemporaryDirectory(prefix="circuit-figure-") as work:
        temp = Path(work)
        art = temp / "art.svg"
        page = temp / "render.html"
        art.write_text(svg, encoding="utf-8")
        page.write_text(
            f"""<!doctype html><html lang="en"><meta charset="utf-8">
<style>
@page {{ size: {width_mm:.6f}mm {height_mm:.6f}mm; margin: 0 }}
html, body {{ margin: 0; padding: 0; background: white; overflow: hidden }}
img {{ display: block; width: {width_px}px; height: {height_px}px }}
@media print {{ img {{ width: {width_mm:.6f}mm; height: {height_mm:.6f}mm }} }}
</style><img src="art.svg" alt=""></html>""", encoding="utf-8")
        if png:
            capture = temp / "capture.png"
            run_browser(browser, temp / "png-profile", page, f"--screenshot={capture}",
                        f"--window-size={max(500, width_px + 32)},{max(480, height_px + 110)}")
            with Image.open(capture) as screenshot:
                if screenshot.width < width_px or screenshot.height < height_px:
                    raise RuntimeError(f"Browser captured {screenshot.size}, smaller than {(width_px, height_px)}")
                crop = screenshot.crop((0, 0, width_px, height_px)).convert("RGB")
                if all(low == high == 255 for low, high in crop.getextrema()):
                    raise RuntimeError("Browser produced a blank capture")
                crop.save(temp / "art.png", dpi=(dpi, dpi), optimize=True)
        if pdf:
            run_browser(browser, temp / "pdf-profile", page, f"--print-to-pdf={temp / 'art.pdf'}",
                        "--no-pdf-header-footer")
            if not (temp / "art.pdf").read_bytes().startswith(b"%PDF-"):
                raise RuntimeError("Chromium did not create a PDF")
        for suffix in ([".svg"] + ([".png"] if png else []) + ([".pdf"] if pdf else [])):
            shutil.copyfile(art.with_suffix(suffix), output.with_suffix(suffix))

