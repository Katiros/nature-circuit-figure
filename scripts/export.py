"""Render SVG to PNG with resvg, with Chromium for PDF and PNG fallback."""

from io import BytesIO
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Lock

from PIL import Image

try:
    from resvg_py import svg_to_bytes
except ModuleNotFoundError as exc:
    if exc.name != "resvg_py":
        raise
    svg_to_bytes = None


_windows_launch_lock = Lock()
SEM_FAILCRITICALERRORS = 0x0001
SEM_NOGPFAULTERRORBOX = 0x0002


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
    raise RuntimeError("Set CIRCUIT_FIGURE_BROWSER to a Chromium or Edge executable for PDF "
                       "or install resvg-py for browser-free PNG export.")


def _start_browser(command, log):
    options = dict(stdout=subprocess.DEVNULL, stderr=log)
    if os.name != "nt":
        return subprocess.Popen(command, **options)

    from ctypes import windll

    kernel32 = windll.kernel32
    # The child inherits the process error mode. Restore it as soon as launch returns.
    with _windows_launch_lock:
        previous = kernel32.GetErrorMode()
        kernel32.SetErrorMode(previous | SEM_FAILCRITICALERRORS | SEM_NOGPFAULTERRORBOX)
        try:
            return subprocess.Popen(command, creationflags=subprocess.CREATE_NO_WINDOW, **options)
        finally:
            kernel32.SetErrorMode(previous)


def _browser_attempt(browser, profile, page, flags):
    command = [browser, "--headless=new", "--disable-gpu", "--disable-extensions",
               "--no-first-run", "--no-default-browser-check", "--disable-background-networking",
               "--disable-crash-reporter", "--disable-breakpad", "--disable-dev-shm-usage",
               "--force-device-scale-factor=1", f"--user-data-dir={profile}", *flags, page.as_uri()]
    with profile.with_suffix(".log").open("w+b") as log, _start_browser(command, log) as process:
        try:
            code = process.wait(timeout=55)
        except subprocess.TimeoutExpired as exc:
            process.kill()
            process.wait()
            raise RuntimeError("Chromium export timed out after 55 seconds") from exc
        if code:
            end = log.seek(0, os.SEEK_END)
            log.seek(max(0, end - 1200))
            raise RuntimeError(f"Chromium export failed ({code}): {log.read().decode(errors='replace')}")


def run_browser(browser, profile, page, destination, *flags):
    destination.unlink(missing_ok=True)

    def attempt(profile, flags):
        _browser_attempt(browser, profile, page, flags)
        if destination.stat().st_size == 0:
            raise RuntimeError("Chromium produced an empty output file")

    try:
        attempt(profile, flags)
    except (OSError, RuntimeError) as first_error:
        if os.name != "nt":
            raise
        destination.unlink(missing_ok=True)
        try:
            attempt(profile.with_name(f"{profile.name}-retry"), ("--no-sandbox", *flags))
        except (OSError, RuntimeError) as retry_error:
            raise RuntimeError(f"{first_error}\nChromium retry failed: {retry_error}") from retry_error


def _save_png(image, destination, dpi, renderer):
    rgb = image.convert("RGB")
    if all(low == high == 255 for low, high in rgb.getextrema()):
        raise RuntimeError(f"{renderer} produced a blank capture")
    rgb.save(destination, dpi=(dpi, dpi), optimize=True)


def _render_png(svg, destination, width, height, dpi):
    # Use the exact pixel viewport for PNG while keeping the delivered SVG in millimeters.
    # 96 dpi gives SVG/CSS absolute units their standard meaning inside that viewport.
    start = svg.index("<svg")
    end = svg.index(">", start)
    pixels = {"width": width, "height": height}
    root = re.sub(r'(?<=\s)(width|height)="[^"]*"',
                  lambda match: f'{match[1]}="{pixels[match[1]]}"',
                  svg[start:end])
    raster_svg = svg[:start] + root + svg[end:]
    raster = svg_to_bytes(svg_string=raster_svg, dpi=96, background="#ffffff",
                          skip_system_fonts=False)
    with Image.open(BytesIO(raster)) as image:
        if image.size != (width, height):
            raise RuntimeError(f"resvg produced {image.size}, expected {(width, height)}")
        _save_png(image, destination, dpi, "resvg")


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
    browser_png = png and svg_to_bytes is None
    with TemporaryDirectory(prefix="circuit-figure-") as work:
        temp = Path(work)
        art = temp / "art.svg"
        art.write_text(svg, encoding="utf-8")
        if png and not browser_png:
            _render_png(svg, art.with_suffix(".png"), width_px, height_px, dpi)
        if browser_png or pdf:
            browser = browser_executable()
            page = temp / "render.html"
            page.write_text(
                f"""<!doctype html><html lang="en"><meta charset="utf-8">
<style>
@page {{ size: {width_mm:.6f}mm {height_mm:.6f}mm; margin: 0 }}
html, body {{ margin: 0; padding: 0; background: white; overflow: hidden }}
img {{ display: block; width: {width_px}px; height: {height_px}px }}
@media print {{ img {{ width: {width_mm:.6f}mm; height: {height_mm:.6f}mm }} }}
</style><img src="art.svg" alt=""></html>""", encoding="utf-8")
        if browser_png:
            capture = temp / "capture.png"
            run_browser(browser, temp / "png-profile", page, capture, f"--screenshot={capture}",
                        f"--window-size={max(500, width_px + 32)},{max(480, height_px + 110)}")
            with Image.open(capture) as screenshot:
                if screenshot.width < width_px or screenshot.height < height_px:
                    raise RuntimeError(f"Browser captured {screenshot.size}, smaller than {(width_px, height_px)}")
                crop = screenshot.crop((0, 0, width_px, height_px))
                _save_png(crop, art.with_suffix(".png"), dpi, "Browser")
        if pdf:
            document = art.with_suffix(".pdf")
            run_browser(browser, temp / "pdf-profile", page, document,
                        f"--print-to-pdf={document}", "--no-pdf-header-footer")
            with document.open("rb") as file:
                if file.read(5) != b"%PDF-":
                    raise RuntimeError("Chromium did not create a PDF")
        for suffix in ([".svg"] + ([".png"] if png else []) + ([".pdf"] if pdf else [])):
            shutil.copyfile(art.with_suffix(suffix), output.with_suffix(suffix))

