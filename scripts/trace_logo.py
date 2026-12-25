from __future__ import annotations

import argparse
import re
from pathlib import Path

import vtracer
from PIL import Image, ImageFilter, ImageOps


def trace_logo(
    input_path: Path,
    output_path: Path,
    threshold: int = 128,
    speckle: int = 4,
    simplify: float = 1.2,
    padding: int = 12,
    upscale: int = 2,
    mode: str = "polygon"
) -> None:
    img = Image.open(input_path).convert("RGB")
    r, _, _ = img.split()

    # Lightly upscale and denoise so vtracer gets smooth, clean edges
    if upscale > 1:
            r = r.resize((img.width * upscale, img.height * upscale), Image.Resampling.LANCZOS)
    r = r.filter(ImageFilter.UnsharpMask(radius=1.5, percent=150, threshold=2))

    # Crop tightly around the bright logo before tracing
    mask = r.point(lambda v: 255 if v > threshold else 0)
    bbox = mask.getbbox()
    if bbox is None:
        raise ValueError("Nothing above --threshold. Try lowering it.")
    r = ImageOps.expand(r.crop(bbox), border=padding, fill=0)

    # Invert so the logo is dark foreground on a white background (for bw mode)
    inverted = ImageOps.invert(r).convert("RGBA")

    cfg = vtracer.Config.bw()
    cfg.mode = mode  # "polygon" for razor-sharp straight edges, "spline" for smooth curves
    cfg.binary_threshold = 255 - threshold
    cfg.corner_threshold = 30      # default is 60; lower keeps corners sharp
    cfg.length_threshold = 2.0     # default is 4.0; finer segment fitting
    cfg.splice_threshold = 30      # default is 45
    cfg.filter_speckle = speckle
    cfg.simplify = simplify        # None = no extra curve smoothing
    cfg.optimize = 2

    svg = cfg.convert_pixels(inverted.tobytes(), inverted.width, inverted.height)

    # Recolor traced dark paths to pure white for your dark-theme banner
    svg = re.sub(r'fill="#0{3,6}"', 'fill="#FFFFFF"', svg, flags=re.IGNORECASE)

    # Ensure viewBox exists and scales cleanly in HTML/notebooks
    if "viewBox=" not in svg:
        svg = svg.replace(
            "<svg ",
            f'<svg viewBox="0 0 {inverted.width} {inverted.height}" ',
            1,
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg, encoding="utf-8")

    size_kb = output_path.stat().st_size / 1024
    print(f"Saved: {output_path} ({inverted.width}x{inverted.height}, {size_kb:.1f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Trace a white-on-blue logo to a crisp white SVG.")
    parser.add_argument("input", nargs="?", default="assets/logo_raw.jpeg", type=Path)
    parser.add_argument("-o", "--output", default="assets/logo_white.svg", type=Path)
    parser.add_argument("--threshold", type=int, default=128, help="Red-channel cutoff (0-255)")
    parser.add_argument("--speckle", type=int, default=4, help="Drop tiny noise patches smaller than X px")
    parser.add_argument("--simplify", type=float, default=1.2, help="Curve smoothing tolerance in px (0.5-2.5)")
    parser.add_argument("--padding", type=int, default=12, help="Margin around cropped logo in px")
    parser.add_argument("--upscale", type=int, default=2, help="Pre-trace upscale factor")
    parser.add_argument("--mode", choices=["polygon", "spline"], default="polygon")
    args = parser.parse_args()

    trace_logo(
        input_path=args.input,
        output_path=args.output,
        threshold=args.threshold,
        speckle=args.speckle,
        simplify=args.simplify,
        padding=args.padding,
        upscale=args.upscale,
        mode=args.mode,
    )


if __name__ == "__main__":
    main()
