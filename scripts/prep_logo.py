from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps


def build_alpha_lut(low: int, high: int, gamma: float) -> list[int]:
    """Map red-channel values to a smooth 0-255 alpha curve."""
    span = max(high - low, 1)
    lut: list[int] = []
    for v in range(256):
        if v <= low:
            lut.append(0)
        elif v >= high:
            lut.append(255)
        else:
            t = (v - low) / span
            lut.append(round((t**gamma) * 255))
    return lut


def prep_logo(
    input_path: Path,
    output_path: Path,
    width: int = 360,
    low: int = 35,
    high: int = 215,
    gamma: float = 1.15,
    padding: int = 8,
    preview: bool = False,
) -> None:
    img = Image.open(input_path).convert("RGB")
    r, _, _ = img.split()

    # 1. Upscale 4x to work at higher precision
    scale = 4
    hi_size = (img.width * scale, img.height * scale)
    r_hi = r.resize(hi_size, Image.Resampling.LANCZOS)

    # 2. Smooth out JPEG blocky noise, then sharpen edges
    r_hi = r_hi.filter(ImageFilter.GaussianBlur(radius=1.5))
    r_hi = r_hi.filter(ImageFilter.UnsharpMask(radius=2.0, percent=140, threshold=3))

    # 3. Snap the alpha curve tightly so blurry halos become crisp edges
    alpha_hi = r_hi.point(build_alpha_lut(low, high, gamma))

    # 4. Merge with pure white and let the rest of the script downscale cleanly
    white = Image.new("RGB", hi_size, (255, 255, 255))
    rgba = Image.merge("RGBA", (*white.split(), alpha_hi))

    # Trim empty transparent margins
    bbox = rgba.getbbox()
    if bbox is None:
        raise ValueError("Resulting image is completely transparent. Lower --low.")
    rgba = rgba.crop(bbox)

    # Resize proportionally with high-quality resampling
    if rgba.width > width:
        ratio = width / rgba.width
        new_size = (width, max(1, round(rgba.height * ratio)))
        rgba = rgba.resize(new_size, Image.Resampling.LANCZOS)

    # Add a small breathing margin around the cropped logo
    if padding > 0:
        rgba = ImageOps.expand(rgba, border=padding, fill=(255, 255, 255, 0))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    rgba.save(output_path, format="PNG", optimize=True)

    size_kb = output_path.stat().st_size / 1024
    print(f"Saved: {output_path} ({rgba.width}x{rgba.height}, {size_kb:.1f} KB)")

    if preview:
        canvas = Image.new("RGBA", (rgba.width + 80, rgba.height + 80), "#070D19")
        canvas.alpha_composite(rgba, (40, 40))
        preview_path = output_path.with_name(f"{output_path.stem}_preview.png")
        canvas.convert("RGB").save(preview_path, format="PNG", optimize=True)
        print(f"Preview: {preview_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract white logo onto transparent PNG.")
    parser.add_argument("input", nargs="?", default="assets/logo_raw.jpeg", type=Path)
    parser.add_argument("-o", "--output", default="assets/logo_white.png", type=Path)
    parser.add_argument("-w", "--width", type=int, default=360, help="Target width in px")
    parser.add_argument("--low", type=int, default=35, help="Cutoff below which pixels are fully transparent")
    parser.add_argument("--high", type=int, default=215, help="Cutoff above which pixels are fully opaque")
    parser.add_argument("--gamma", type=float, default=1.15, help="Curve tightness (>1 sharpens edges/reduces glow)")
    parser.add_argument("--padding", type=int, default=8, help="Transparent padding in px")
    parser.add_argument("--preview", action="store_true", help="Also save a preview on #070D19 dark canvas")
    args = parser.parse_args()

    prep_logo(
        input_path=args.input,
        output_path=args.output,
        width=args.width,
        low=args.low,
        high=args.high,
        gamma=args.gamma,
        padding=args.padding,
        preview=args.preview,
    )


if __name__ == "__main__":
    main()
