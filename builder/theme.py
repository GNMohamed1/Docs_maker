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
ROOT_DIR = Path(__file__).resolve().parent.parent  # ieee-python-workshop/
ASSETS_DIR = ROOT_DIR / "assets"                   # Local logos & images
SESSIONS_DIR = ROOT_DIR / "sessions"               # Source .py files (session_01.py, ...)
DIST_DIR = ROOT_DIR / "dist"                       # Compiled output .ipynb files

# =============================================================================
# GLOBAL LOGO SETTINGS  <-- EDIT THESE
# =============================================================================
# 1. Local file stored inside `assets/` (used when embedding)
LOGO_FILENAME = "logo_white.svg"

# 2. Public URL for global access (Colab, GitHub preview, and online Jupyter).
#    Leave as "" while testing locally. Once pushed to a public GitHub repo, set to:
#    "https://raw.githubusercontent.com/USER/REPO/main/assets/logo_white.svg?sanitize=true"
LOGO_PUBLIC_URL = "https://raw.githubusercontent.com/GNMohamed1/Docs_maker/main/assets/logo_white.svg?sanitize=true"

# 3. How the logo is inserted into the notebook's <img src="..."> tag:
#    - "auto"  : Uses LOGO_PUBLIC_URL if set; otherwise embeds the local file.
#    - "url"   : Always uses LOGO_PUBLIC_URL (best for SVG in Colab + GitHub).
#    - "embed" : Always base64-encodes the local file (works offline in Jupyter;
#                note that Colab/GitHub block base64 SVGs, so use a PNG if needed).
LOGO_MODE = "auto"

# =============================================================================
# DARK-THEME COLOR PALETTE  <-- EDIT THESE TO RE-SKIN ALL SESSIONS
# =============================================================================
COLORS = {
    # Backgrounds
    "canvas": "#070D19",        # Deepest dark (banner start, code boxes, footer, pills)
    "surface": "#0F172A",       # Main card background (theory, exercise, callout)
    "surface_alt": "#162033",   # Slightly lighter nested box (hints, model answers)
    "border": "#1E293B",        # Subtle outline around cards and code blocks

    # IEEE Brand Accents
    "brand_blue": "#025AB2",    # Primary blue (banner end, Code card stripe, Starter badge)
    "brand_navy": "#003878",    # Deep navy (banner gradient midpoint, Python badge)
    "cyan": "#38BDF8",          # Highlight glow (section headers, Theory stripe, inline code)

    # Typography
    "text": "#F8FAFC",          # Primary readable text on dark surfaces
    "muted": "#94A3B8",         # Subtitles, metadata, footer text

    # Semantic Accents
    "warning": "#F59E0B",       # Hint toggle & warning callouts
    "success": "#22C55E",       # Model answers, Warm-up badge, Solutions badge
    "purple": "#A78BFA",        # Challenge badge & mini-project callouts
}

# =============================================================================
# TYPOGRAPHY (safe system stacks — @import fonts don't load reliably in Colab)
# =============================================================================
FONT_SANS = "'Montserrat', 'Segoe UI', system-ui, -apple-system, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Code', 'Consolas', monospace"

# Explicit MIME types (safer than Python's `mimetypes` module on Windows,
# where the registry can occasionally report .svg as text/plain)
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

    Returns a tuple of `(src, description)`:
      - `src`: A public HTTPS URL, a base64 `data:` URI, or `None` if unavailable.
      - `description`: Short human-readable status printed by `build.py`.

    Cached with `@lru_cache` so the file is only read/encoded once per build run.
    """
    clean_url = public_url.strip()

    # Decide which strategy to apply
    if mode not in {"auto", "url", "embed"}:
        raise ValueError(f"LOGO_MODE must be 'auto', 'url', or 'embed' (got {mode!r}).")

    use_url = mode == "url" or (mode == "auto" and bool(clean_url))

    if use_url:
        if not clean_url:
            return None, "missing (LOGO_MODE='url' but LOGO_PUBLIC_URL is empty)"
        return clean_url, f"public URL ({clean_url})"

    # Fallback / explicit embed: read the local file from assets/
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
