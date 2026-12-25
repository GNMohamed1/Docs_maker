"""
Central brand configuration for all workshop notebooks.

Edit THIS file whenever you want to change:
  - Colors across every session
  - Font families
  - The logo file, public URL, or loading mode (shared globally by all components)
"""

from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

# =============================================================================
# PROJECT PATHS (auto-detected relative to this file; rarely needs editing)
# =============================================================================
ROOT_DIR = Path(__file__).resolve().parent.parent  # project root
ASSETS_DIR = ROOT_DIR / "assets"                   # Local logos & images
SESSIONS_DIR = ROOT_DIR / "sessions"               # Source .py files (session_01.py, ...)
DIST_DIR = ROOT_DIR / "dist"                       # Compiled output .ipynb files

# =============================================================================
# GLOBAL LOGO SETTINGS  <-- EDIT THESE
# =============================================================================
LOGO_FILENAME = "logo_white.svg"
LOGO_PUBLIC_URL = "https://raw.githubusercontent.com/GNMohamed1/Docs_maker/main/assets/logo_white.svg?sanitize=true"

# "auto"  : Uses LOGO_PUBLIC_URL if set; otherwise embeds the local file.
# "url"   : Always uses LOGO_PUBLIC_URL (best for SVG in Colab + GitHub).
# "embed" : Always base64-encodes the local file (works offline in Jupyter;
#           note that Colab/GitHub block base64 SVGs, so use PNG if offline).
LOGO_MODE = "auto"

# =============================================================================
# DARK-THEME COLOR PALETTE  <-- EDIT THESE TO RE-SKIN ALL SESSIONS
# =============================================================================
COLORS = {
    # Layered dark surfaces (strong separation for readability on any screen)
    "canvas": "#050A14",        # Deepest backdrop (notebook background, footer, badges)
    "code_bg": "#080E1B",       # Recessed dark surface (code cells & snippet boxes)
    "surface": "#0C1425",       # Main card body (theory, exercise, callout)
    "surface_alt": "#121E36",   # Elevated card header bar, hints, model answers

    # Borders (crisp enough to survive dim projectors)
    "border": "#24344D",        # Primary card & editor outline
    "border_subtle": "#1A273D", # Internal dividers (header separator, gutter)

    # IEEE Brand Accents
    "brand_blue": "#025AB2",        # Primary IEEE blue
    "brand_blue_bright": "#2589F5", # Brighter hover/badge blue for dark contrast
    "brand_navy": "#003878",        # Deep IEEE navy (banner gradient midpoint)
    "cyan": "#38BDF8",              # Primary highlight glow (rocket/HUD accent)
    "cyan_bright": "#7DD3FC",       # Inline code text (high contrast on code_bg)

    # Typography
    "text": "#FFFFFF",          # Headings, titles, and **bold** emphasis
    "text_body": "#E2E8F0",     # Primary reading text (bright, easy on the eyes)
    "muted": "#CBD5E1",         # Subtitles & *italic* notes
    "label": "#94A3B8",         # Small uppercase labels & footer metadata

    # Semantic Accents
    "warning": "#FBBF24",       # Hints & warning callouts
    "success": "#34D399",       # Model answers, Warm-up badge, Solutions badge
    "purple": "#C084FC",        # Challenge badge & mini-project callouts

    # Soft translucent fills for badges, tinted headers, and callouts
    "cyan_tint": "rgba(56, 189, 248, 0.12)",
    "blue_tint": "rgba(37, 137, 245, 0.16)",
    "success_tint": "rgba(52, 211, 153, 0.12)",
    "warning_tint": "rgba(251, 191, 36, 0.12)",
    "purple_tint": "rgba(192, 132, 252, 0.14)",
}

# =============================================================================
# TYPOGRAPHY (safe system stacks — @import fonts don't load reliably in Colab)
# =============================================================================
FONT_SANS = "'Montserrat', 'Segoe UI', system-ui, -apple-system, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Code', 'Consolas', monospace"

_MIME_TYPES = {
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


@lru_cache(maxsize=4)
def load_logo_src(
    filename: str = LOGO_FILENAME,
    public_url: str = LOGO_PUBLIC_URL,
    mode: str = LOGO_MODE,
) -> tuple[str | None, str]:
    """
    Resolve the logo into a value usable inside an HTML <img src="..."> tag.
    Returns `(src, description)` and caches the result for the build run.
    """
    clean_url = public_url.strip()

    if mode not in {"auto", "url", "embed"}:
        raise ValueError(f"LOGO_MODE must be 'auto', 'url', or 'embed' (got {mode!r}).")

    use_url = mode == "url" or (mode == "auto" and bool(clean_url))

    if use_url:
        if not clean_url:
            return None, "missing (LOGO_MODE='url' but LOGO_PUBLIC_URL is empty)"
        return clean_url, f"public URL ({clean_url})"

    path = ASSETS_DIR / filename
    if not path.is_file():
        return None, f"missing (file not found: assets/{filename})"

    suffix = path.suffix.lower()
    mime = _MIME_TYPES.get(suffix)
    if mime is None:
        raise ValueError(f"Unsupported logo extension {suffix!r}. Use: {', '.join(_MIME_TYPES)}")

    raw_bytes = path.read_bytes()
    encoded = base64.b64encode(raw_bytes).decode("ascii")
    size_kb = len(raw_bytes) / 1024

    note = f"embedded assets/{filename} ({size_kb:.1f} KB)"
    if suffix == ".svg":
        note += " [Jupyter OK; set LOGO_PUBLIC_URL for Colab/GitHub]"
    return f"data:{mime};base64,{encoded}", note
