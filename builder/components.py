"""
Reusable dark-theme HTML/CSS UI blocks for notebook Markdown cells,
plus the optional Jupyter UI theme injector (`jupyter_theme_code`).

Why inline CSS?
  Google Colab strips `<style>` blocks inside Markdown cells, so every color,
  padding, border, and font is written directly inside `style="..."`.
  Effects like `box-shadow` and `filter` degrade gracefully if stripped.

Common tweaks:
  - Logo size inside banner : `LOGO_WIDTH_PX` below (default 185)
  - Card reading text size  : `font-size:15.5px` in card helpers
  - Notebook max width      : `max-width: 980px` inside `jupyter_theme_code()`
"""

from __future__ import annotations

import html
import re

from builder.theme import COLORS as C
from builder.theme import FONT_MONO, FONT_SANS, load_logo_src

# Adjust this single constant to scale the SVG logo in the hero banner
LOGO_WIDTH_PX = 185

# Inline Markdown regex patterns
_CODE_RE = re.compile(r"`([^`]+)`")          # `inline code`
_BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")    # **bold text**
_ITALIC_RE = re.compile(r"\*([^*\n]+)\*")    # *italic text*
_NUM_LIST_RE = re.compile(r"^(\d+\.)\s+(.*)$")


# =============================================================================
# INTERNAL HELPERS
# =============================================================================
def _md_inline(text: str) -> str:
    """
    Convert simple Markdown inside raw HTML cards.

    Supports:
      - `inline code` (protected first so `*` inside `a * b` isn't treated as italic)
      - **bold** and *italic*
      - Bullet lines starting with `• ` and numbered lines (`1. `, `2. `, ...)
    """
    escaped = html.escape(text.strip())

    # 1. Extract and protect `inline code` spans before parsing **bold** / *italic*
    code_tokens: list[str] = []

    def _save_code(match: re.Match[str]) -> str:
        pill = (
            f'<code style="background:{C["code_bg"]}; color:{C["cyan_bright"]}; '
            f'padding:2px 7px; border-radius:5px; border:1px solid {C["border"]}; '
            f'font-family:{FONT_MONO}; font-size:0.88em; font-weight:500;">'
            f"{match.group(1)}</code>"
        )
        code_tokens.append(pill)
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    protected = _CODE_RE.sub(_save_code, escaped)

    # 2. Apply bold and italic formatting
    protected = _BOLD_RE.sub(
        lambda m: f'<strong style="color:{C["text"]}; font-weight:700;">{m.group(1)}</strong>',
        protected,
    )
    protected = _ITALIC_RE.sub(
        lambda m: f'<em style="color:{C["muted"]};">{m.group(1)}</em>',
        protected,
    )

    # 3. Format lines with crisp spacing and hanging indents for lists
    lines: list[str] = []
    for raw_line in protected.splitlines():
        line = raw_line.strip()
        if not line:
            lines.append('<div style="height:6px;"></div>')
        elif line.startswith("• "):
            content = line[2:]
            lines.append(
                f'<div style="padding-left:18px; text-indent:-12px; margin:5px 0;">'
                f'<span style="color:{C["cyan"]}; font-weight:700; margin-right:6px;">•</span>'
                f"{content}</div>"
            )
        else:
            num_match = _NUM_LIST_RE.match(line)
            if num_match:
                lines.append(
                    f'<div style="padding-left:24px; text-indent:-24px; margin:5px 0;">'
                    f'<span style="color:{C["cyan"]}; font-weight:700; margin-right:6px;">'
                    f"{num_match.group(1)}</span>{num_match.group(2)}</div>"
                )
            else:
                lines.append(f'<div style="margin:4px 0;">{line}</div>')

    # 4. Restore protected inline code pills
    rendered = "".join(lines)
    for idx, pill in enumerate(code_tokens):
        rendered = rendered.replace(f"\x00CODE{idx}\x00", pill)
    return rendered


def _pill(label: str, color: str, bg: str | None = None) -> str:
    """Small rounded tag shown inside card headers and banners."""
    fill = bg or C["canvas"]
    return (
        f'<span style="display:inline-block; font-size:11px; font-weight:700; '
        f'letter-spacing:0.9px; text-transform:uppercase; color:{color}; '
        f'background:{fill}; border:1px solid {color}; '
        f'padding:3px 10px; border-radius:999px; margin-right:6px; vertical-align:middle;">'
        f"{html.escape(label)}</span>"
    )


def _hero_badge(label: str, value: str, accent: str) -> str:
    """
    Offline-safe, two-tone split pill for the hero banner (replaces shields.io
    so badges render identically without internet and match the exact font/radius).
    """
    return (
        f'<span style="display:inline-block; font-size:11.5px; font-family:{FONT_SANS}; '
        f'border:1px solid {C["border"]}; border-radius:6px; overflow:hidden; '
        f'margin-right:8px; margin-bottom:4px; vertical-align:middle;">'
        f'<span style="display:inline-block; background:{C["canvas"]}; color:{C["muted"]}; '
        f'padding:4px 9px; font-weight:600;">{html.escape(label)}</span>'
        f'<span style="display:inline-block; background:{accent}; color:{C["text"]}; '
        f'padding:4px 9px; font-weight:700; letter-spacing:0.4px;">{html.escape(value)}</span>'
        f"</span>"
    )


# =============================================================================
# PUBLIC MARKDOWN COMPONENTS (called by SessionBuilder in session_api.py)
# =============================================================================
def hero_banner(
    session_number: int,
    title: str,
    subtitle: str,
    mode: str = "starter",
    colab_url: str | None = None,
) -> str:
    """Top gradient banner with radial glow, offline-safe badges, and SVG logo."""
    logo_src, _ = load_logo_src()
    logo_cell_width = LOGO_WIDTH_PX + 24

    logo_html = (
        f'<img class="ieee-logo" src="{html.escape(logo_src, quote=True)}" '
        f'alt="IEEE El-Shorouk Academy" '
        f'width="{LOGO_WIDTH_PX}" '
        f'style="width:{LOGO_WIDTH_PX}px; height:auto; max-width:none; display:block; '
        f'margin-left:24px; filter:drop-shadow(0 0 14px rgba(56, 189, 248, 0.35));">'
        if logo_src
        else ""
    )

    mode_label = "STARTER" if mode == "starter" else "SOLUTIONS"
    mode_color = C["brand_blue"] if mode == "starter" else "#059669"

    badges = "".join(
        [
            _hero_badge("Session", f"{session_number:02d}", C["brand_blue"]),
            _hero_badge("Python", "3.11+", C["brand_navy"]),
            _hero_badge("Edition", mode_label, mode_color),
        ]
    )

    if colab_url:
        badges += (
            f'<a href="{html.escape(colab_url, quote=True)}" target="_blank" '
            f'style="text-decoration:none; vertical-align:middle;">'
            f'<img src="https://colab.research.google.com/assets/colab-badge.svg" '
            f'alt="Open In Colab" style="height:24px; vertical-align:middle; margin-bottom:4px;"></a>'
        )

    # Borderless <table> keeps the logo cleanly right-aligned in both Colab and Jupyter.
    return f"""<div class="ieee-hero" style="background:radial-gradient(circle at 86% 45%, rgba(56, 189, 248, 0.24) 0%, rgba(2, 90, 178, 0.0) 48%), linear-gradient(135deg, {C["canvas"]} 0%, #071936 52%, {C["brand_navy"]} 82%, {C["brand_blue"]} 100%); border:1px solid {C["brand_blue"]}; border-top:3px solid {C["cyan"]}; border-radius:16px; padding:32px 34px; color:{C["text"]}; font-family:{FONT_SANS}; box-shadow:0 14px 36px rgba(2, 90, 178, 0.22); margin-bottom:8px;">
  <table style="width:100%; border-collapse:collapse; border:none; background:transparent;">
    <tr style="background:transparent;">
      <td style="border:none; vertical-align:middle; padding:0; text-align:left; background:transparent;">
        <div style="display:inline-block; font-size:11px; font-weight:700; letter-spacing:1.8px; text-transform:uppercase; color:{C["cyan"]}; background:rgba(5, 10, 20, 0.55); border:1px solid rgba(56, 189, 248, 0.35); padding:4px 12px; border-radius:999px; margin-bottom:14px;">
          IEEE El-Shorouk Academy • Python Workshop
        </div>
        <div style="font-size:34px; font-weight:800; line-height:1.15; letter-spacing:-0.4px; margin:0 0 8px 0; color:{C["text"]};">
          Session {session_number}: {html.escape(title)}
        </div>
        <div style="font-size:15.5px; color:{C["muted"]}; margin-bottom:20px; line-height:1.5;">
          {html.escape(subtitle)}
        </div>
        <div>{badges}</div>
      </td>
      <td style="border:none; vertical-align:middle; text-align:right; padding:0; width:{logo_cell_width}px; background:transparent;">
        {logo_html}
      </td>
    </tr>
  </table>
</div>"""


def section_header(
    number: int,
    title: str,
    subtitle: str = "",
    total_sections: int | None = None,
) -> str:
    """
    Native Markdown `##` heading (indexed by Jupyter/Colab sidebar ToC)
    paired with a compact progress & subtitle bar—no repeated title text.
    """
    step_label = (
        f"PART {number:02d} / {total_sections:02d}"
        if total_sections and total_sections > 0
        else f"PART {number:02d}"
    )

    progress_html = ""
    if total_sections and total_sections > 0:
        pct = max(6, min(100, round((number / total_sections) * 100)))
        progress_html = (
            f'<td style="border:none; padding:0; width:140px; vertical-align:middle; background:transparent;">'
            f'  <div style="background:{C["canvas"]}; border:1px solid {C["border"]}; border-radius:999px; height:7px; overflow:hidden;">'
            f'    <div class="ieee-progress-fill" style="width:{pct}%; height:100%; background:linear-gradient(90deg, {C["brand_blue"]}, {C["cyan"]}); border-radius:999px;"></div>'
            f"  </div>"
            f"</td>"
        )

    sub_text = html.escape(subtitle) if subtitle else "Complete the theory and coding exercises below."

    return (
        f"## Part {number}: {title}\n\n"
        f'<div class="ieee-section-bar" style="background:linear-gradient(90deg, {C["surface_alt"]} 0%, {C["surface"]} 100%); '
        f'border:1px solid {C["border"]}; border-left:4px solid {C["cyan"]}; '
        f'border-radius:0 10px 10px 0; padding:11px 18px; font-family:{FONT_SANS}; margin-bottom:4px;">\n'
        f'  <table style="width:100%; border-collapse:collapse; border:none; background:transparent;">\n'
        f'    <tr style="background:transparent;">\n'
        f'      <td style="border:none; padding:0 14px 0 0; vertical-align:middle; text-align:left; background:transparent;">\n'
        f'        <span style="font-size:11px; font-weight:800; letter-spacing:1.2px; color:{C["cyan"]}; '
        f'margin-right:10px; font-family:{FONT_MONO};">{step_label}</span>\n'
        f'        <span style="font-size:14px; color:{C["muted"]};">{sub_text}</span>\n'
        f"      </td>\n"
        f"      {progress_html}\n"
        f"    </tr>\n"
        f"  </table>\n"
        f"</div>"
    )


def callout(title: str, body: str, kind: str = "info") -> str:
    """
    Highlighted note box for ground rules, tips, warnings, or mini-projects.
    Valid `kind` values: "info" | "warning" | "success" | "project".
    """
    styles = {
        "info": (C["brand_blue_bright"], C["blue_tint"], "ℹ"),
        "warning": (C["warning"], C["warning_tint"], "⚠"),
        "success": (C["success"], C["success_tint"], "✓"),
        "project": (C["purple"], C["purple_tint"], "★"),
    }
    accent, tint, icon = styles.get(kind, styles["info"])

    return f"""<div class="ieee-callout" style="background:linear-gradient(135deg, {tint} 0%, {C["surface"]} 60%); border:1px solid {C["border"]}; border-left:4px solid {accent}; border-radius:12px; padding:18px 22px; color:{C["text_body"]}; font-family:{FONT_SANS}; font-size:15.5px; line-height:1.7; box-shadow:0 6px 20px rgba(0, 0, 0, 0.22); margin:8px 0;">
  <div style="font-weight:800; color:{accent}; margin-bottom:8px; font-size:16.5px; letter-spacing:0.2px;">
    <span style="display:inline-block; margin-right:8px;">{icon}</span>{html.escape(title)}
  </div>
  <div style="color:{C["text_body"]};">{_md_inline(body)}</div>
</div>"""


def theory_card(
    number: str,
    title: str,
    prompt: str,
    code: str | None = None,
    solution: str | None = None,
    mode: str = "starter",
) -> str:
    """
    Two-zone card for conceptual, predict-the-output, or spot-the-bug questions.
    In `solutions` mode, embeds a green Model Answer block inside the card.
    """
    code_html = ""
    if code:
        escaped_code = html.escape(code.strip("\n"))
        code_html = (
            f'<div style="background:{C["code_bg"]}; border:1px solid {C["border"]}; '
            f'border-radius:10px; overflow:hidden; margin:14px 0 6px 0;">'
            f'  <div style="background:{C["canvas"]}; border-bottom:1px solid {C["border_subtle"]}; '
            f'padding:6px 12px; font-family:{FONT_MONO}; font-size:11px; color:{C["label"]};">'
            f'    <span style="display:inline-block; width:9px; height:9px; border-radius:50%; background:#EF4444; margin-right:5px;"></span>'
            f'    <span style="display:inline-block; width:9px; height:9px; border-radius:50%; background:#F59E0B; margin-right:5px;"></span>'
            f'    <span style="display:inline-block; width:9px; height:9px; border-radius:50%; background:#22C55E; margin-right:10px;"></span>'
            f"    read_only.py"
            f"  </div>"
            f'  <pre style="margin:0; padding:14px 16px; overflow-x:auto; background:transparent; '
            f'color:{C["text"]}; font-family:{FONT_MONO}; font-size:14px; line-height:1.6;">'
            f"<code>{escaped_code}</code></pre>"
            f"</div>"
        )

    footer_html = ""
    if mode == "solutions" and solution:
        footer_html = (
            f'<div style="background:{C["success_tint"]}; border-top:1px solid {C["border_subtle"]}; '
            f'padding:14px 22px;">'
            f'  <div style="font-size:11.5px; font-weight:800; letter-spacing:1px; color:{C["success"]}; '
            f'text-transform:uppercase; margin-bottom:6px;">✓ Model Answer</div>'
            f'  <div style="color:{C["text_body"]}; font-size:15px; line-height:1.65;">{_md_inline(solution)}</div>'
            f"</div>"
        )
    elif mode == "starter":
        footer_html = (
            f'<div style="background:{C["canvas"]}; border-top:1px solid {C["border_subtle"]}; '
            f'padding:8px 22px; font-size:12.5px; color:{C["label"]};">'
            f"✎ Write your answer in the cell below before moving on."
            f"</div>"
        )

    return f"""<div class="ieee-card ieee-card-theory" style="background:{C["surface"]}; border:1px solid {C["border"]}; border-left:4px solid {C["cyan"]}; border-radius:12px; overflow:hidden; color:{C["text_body"]}; font-family:{FONT_SANS}; box-shadow:0 6px 20px rgba(0, 0, 0, 0.24); margin:10px 0 4px 0;">
  <div style="background:{C["surface_alt"]}; border-bottom:1px solid {C["border_subtle"]}; padding:12px 22px;">
    <table style="width:100%; border-collapse:collapse; border:none; background:transparent;">
      <tr style="background:transparent;">
        <td style="border:none; padding:0; text-align:left; vertical-align:middle; background:transparent;">
          {_pill("Theory", C["cyan"], C["cyan_tint"])}
          <strong style="font-size:17.5px; color:{C["text"]}; vertical-align:middle;">{html.escape(title)}</strong>
        </td>
        <td style="border:none; padding:0; text-align:right; vertical-align:middle; background:transparent; white-space:nowrap;">
          <span style="font-family:{FONT_MONO}; font-size:12.5px; font-weight:700; color:{C["label"]};">Q {html.escape(number)}</span>
        </td>
      </tr>
    </table>
  </div>
  <div style="padding:18px 22px; font-size:15.5px; line-height:1.7;">
    {_md_inline(prompt)}
    {code_html}
  </div>
  {footer_html}
</div>"""


def exercise_card(
    number: str,
    title: str,
    prompt: str,
    difficulty: str = "Practice",
    hint: str | None = None,
    has_tests: bool = False,
) -> str:
    """
    Two-zone card for coding exercises, with optional collapsible `<details>` hint
    and an `✓ Auto-Check` indicator when an `assert` cell follows.
    """
    diff_styles = {
        "Warm-up": (C["success"], C["success_tint"]),
        "Practice": (C["brand_blue_bright"], C["blue_tint"]),
        "Challenge": (C["purple"], C["purple_tint"]),
    }
    diff_color, diff_bg = diff_styles.get(difficulty, diff_styles["Practice"])

    check_tag = (
        f'<span style="font-size:11.5px; font-weight:700; color:{C["success"]}; '
        f'margin-right:10px;">✓ Auto-Check</span>'
        if has_tests
        else ""
    )

    hint_html = ""
    if hint:
        hint_html = (
            f'<details class="ieee-hint" style="margin-top:14px; background:{C["surface_alt"]}; '
            f'border:1px solid {C["border"]}; border-left:3px solid {C["warning"]}; '
            f'border-radius:8px; padding:10px 14px;">'
            f'<summary style="cursor:pointer; font-weight:700; color:{C["warning"]}; font-size:13.5px;">'
            f"💡 Need a hint? Click to reveal</summary>"
            f'<div class="ieee-hint-body" style="margin-top:8px; padding-top:8px; border-top:1px solid {C["border_subtle"]}; '
            f'color:{C["text_body"]}; font-size:14.5px; line-height:1.6;">{_md_inline(hint)}</div>'
            f"</details>"
        )

    return f"""<div class="ieee-card ieee-card-code" style="background:{C["surface"]}; border:1px solid {C["border"]}; border-left:4px solid {C["brand_blue_bright"]}; border-radius:12px; overflow:hidden; color:{C["text_body"]}; font-family:{FONT_SANS}; box-shadow:0 6px 20px rgba(0, 0, 0, 0.24); margin:12px 0 4px 0;">
  <div style="background:{C["surface_alt"]}; border-bottom:1px solid {C["border_subtle"]}; padding:12px 22px;">
    <table style="width:100%; border-collapse:collapse; border:none; background:transparent;">
      <tr style="background:transparent;">
        <td style="border:none; padding:0; text-align:left; vertical-align:middle; background:transparent;">
          {_pill("Code", C["brand_blue_bright"], C["blue_tint"])}
          {_pill(difficulty, diff_color, diff_bg)}
          <strong style="font-size:17.5px; color:{C["text"]}; vertical-align:middle;">{html.escape(title)}</strong>
        </td>
        <td style="border:none; padding:0; text-align:right; vertical-align:middle; background:transparent; white-space:nowrap;">
          {check_tag}<span style="font-family:{FONT_MONO}; font-size:12.5px; font-weight:700; color:{C["label"]};">EX {html.escape(number)}</span>
        </td>
      </tr>
    </table>
  </div>
  <div style="padding:18px 22px; font-size:15.5px; line-height:1.7;">
    {_md_inline(prompt)}
    {hint_html}
  </div>
</div>"""


def footer(
    session_number: int,
    note: str = "IEEE El-Shorouk Academy Student Branch • Python Workshop",
) -> str:
    """Centered dark bar with a glowing gradient divider at the bottom of the sheet."""
    return (
        f'<div style="background:{C["canvas"]}; border:1px solid {C["border"]}; '
        f'border-radius:12px; overflow:hidden; text-align:center; font-family:{FONT_SANS}; margin-top:28px;">'
        f'  <div class="ieee-footer-line" style="height:2px; background:linear-gradient(90deg, transparent 0%, {C["brand_blue"]} 25%, {C["cyan"]} 50%, {C["brand_blue"]} 75%, transparent 100%);"></div>'
        f'  <div style="padding:18px 24px;">'
        f'    <div style="font-size:13px; font-weight:700; color:{C["text"]}; letter-spacing:0.3px;">'
        f"      Session {session_number:02d} • End of Practice Sheet"
        f"    </div>"
        f'    <div style="font-size:12.5px; color:{C["label"]}; margin-top:4px; line-height:1.5;">'
        f"      {html.escape(note)}"
        f"    </div>"
        f"  </div>"
        f"</div>"
    )


# =============================================================================
# JUPYTER EDITOR THEME INJECTOR (optional first code cell)
# =============================================================================
def jupyter_theme_code() -> str:
    """
    Return a Python snippet that styles JupyterLab 4 / Notebook 7 (and Classic
    Jupyter v6) to match the dark workshop sheet.

    In Google Colab and VS Code, `<style>` tags are sandboxed and safely ignored;
    only the small "Environment Ready" confirmation pill is displayed.
    """
    return f'''# Run this cell once (Shift + Enter) to apply the IEEE dark theme in Jupyter
import sys
from IPython.display import HTML, display

py_ver = sys.version.split()[0]

display(HTML("""
<style>
  /* --- JupyterLab 4 / Notebook 7 variables --- */
  :root {{
    --jp-layout-color0: {C["canvas"]};
    --jp-layout-color1: {C["surface"]};
    --jp-layout-color2: {C["surface_alt"]};
    --jp-layout-color3: {C["border"]};
    --jp-border-color0: {C["border"]};
    --jp-border-color1: {C["border"]};
    --jp-border-color2: {C["border_subtle"]};

    /* Brand & focus */
    --jp-brand-color0: {C["brand_navy"]};
    --jp-brand-color1: {C["brand_blue"]};
    --jp-brand-color2: {C["brand_blue_bright"]};
    --jp-brand-color3: {C["cyan"]};

    /* Code editor typography & background */
    --jp-cell-editor-background: {C["code_bg"]};
    --jp-cell-editor-active-background: #0A1222;
    --jp-cell-editor-border-color: {C["border"]};
    --jp-cell-editor-active-border-color: {C["cyan"]};
    --jp-code-font-size: 14.5px;
    --jp-code-line-height: 1.6;
    --jp-content-font-size1: 15.5px;
    --jp-content-line-height: 1.65;

    /* High-contrast UI & content text (safe even if starting in Light Mode) */
    --jp-content-font-color0: {C["text"]};
    --jp-content-font-color1: {C["text_body"]};
    --jp-content-font-color2: {C["muted"]};
    --jp-content-font-color3: {C["label"]};
    --jp-ui-font-color0: {C["text"]};
    --jp-ui-font-color1: {C["text_body"]};
    --jp-ui-font-color2: {C["muted"]};
    --jp-ui-font-color3: {C["label"]};

    /* Crisp syntax highlighting */
    --jp-mirror-editor-keyword-color: #38BDF8;
    --jp-mirror-editor-atom-color: #C084FC;
    --jp-mirror-editor-number-color: #FBBF24;
    --jp-mirror-editor-def-color: #60A5FA;
    --jp-mirror-editor-variable-color: #F8FAFC;
    --jp-mirror-editor-variable-2-color: #7DD3FC;
    --jp-mirror-editor-property-color: #93C5FD;
    --jp-mirror-editor-operator-color: #38BDF8;
    --jp-mirror-editor-comment-color: #7C93B0;
    --jp-mirror-editor-string-color: #34D399;
    --jp-mirror-editor-string-2-color: #6EE7B7;
    --jp-mirror-editor-builtin-color: #C084FC;
    --jp-mirror-editor-error-color: #FB7185;
  }}

  /* Subtle blueprint dot-grid canvas behind the cells */
  .jp-Notebook {{
    background-color: {C["canvas"]} !important;
    background-image:
      radial-gradient(circle at 15% 0%, rgba(2, 90, 178, 0.14), transparent 38%),
      radial-gradient(rgba(56, 189, 248, 0.06) 1px, transparent 1px) !important;
    background-size: 100% 100%, 24px 24px !important;
    background-attachment: fixed !important;
    padding-top: 18px !important;
    padding-bottom: 48px !important;
  }}

  /* Comfortable reading width on wide screens (comment out to go full-width) */
  .jp-Notebook .jp-Cell {{
    max-width: 980px;
    margin-left: auto;
    margin-right: auto;
  }}

  /* Rounded code cells with a subtle cyan glow when active */
  .jp-CodeCell .jp-InputArea-editor {{
    border-radius: 10px !important;
    padding: 4px 2px !important;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
  }}
  .jp-CodeCell.jp-mod-active .jp-InputArea-editor {{
    box-shadow: 0 0 0 1px {C["cyan"]}, 0 0 18px rgba(56, 189, 248, 0.14) !important;
  }}
  .cm-editor, .cm-scroller {{
    font-family: {FONT_MONO} !important;
    font-size: 14.5px !important;
    line-height: 1.6 !important;
  }}
  .cm-cursor {{
    border-left: 2px solid {C["cyan"]} !important;
  }}
  .cm-gutters {{
    background-color: {C["canvas"]} !important;
    color: {C["label"]} !important;
    border-right: 1px solid {C["border_subtle"]} !important;
  }}

  /* Output text & native ## section headings */
  .jp-OutputArea-output pre {{
    color: {C["text_body"]} !important;
    font-size: 14px !important;
    line-height: 1.55 !important;
  }}
  .jp-RenderedHTMLCommon h2 {{
    color: {C["text"]} !important;
    font-family: {FONT_SANS} !important;
    font-size: 24px !important;
    font-weight: 800 !important;
    letter-spacing: -0.3px !important;
    margin-top: 30px !important;
    margin-bottom: 8px !important;
  }}

  /* Style the student "Your Answer" blockquote as a clean dark answer pad */
  .jp-RenderedHTMLCommon blockquote {{
    background: {C["surface_alt"]} !important;
    border-left: 3px dashed {C["cyan"]} !important;
    border-radius: 0 8px 8px 0 !important;
    padding: 12px 16px !important;
    margin: 6px 0 14px 0 !important;
    color: {C["text_body"]} !important;
  }}

  /* Thin dark scrollbars */
  ::-webkit-scrollbar {{ width: 8px; height: 8px; }}
  ::-webkit-scrollbar-track {{ background: {C["canvas"]}; }}
  ::-webkit-scrollbar-thumb {{ background: {C["border"]}; border-radius: 4px; }}
  ::-webkit-scrollbar-thumb:hover {{ background: {C["brand_blue"]}; }}

  /* --- Classic Jupyter Notebook (v6) fallback --- */
  body, #notebook {{
    background-color: {C["canvas"]} !important;
  }}
  #notebook-container {{
    background-color: transparent !important;
    box-shadow: none !important;
    width: 980px !important;
    max-width: 96% !important;
  }}

  /* =========================================================================
       ANIMATIONS & INTERACTIVE EFFECTS (Jupyter; safely ignored in Colab)
       ========================================================================= */

    /* --- Keyframes --- */
    @keyframes ieee-float {{
      0%, 100% {{
        transform: translateY(0px);
        filter: drop-shadow(0 0 12px rgba(56, 189, 248, 0.35));
      }}
      50% {{
        transform: translateY(-6px);
        filter: drop-shadow(0 0 22px rgba(56, 189, 248, 0.65));
      }}
    }}

    @keyframes ieee-sheen {{
      0%   {{ transform: translateX(-140%) skewX(-22deg); }}
      18%  {{ transform: translateX(280%) skewX(-22deg); }}
      100% {{ transform: translateX(280%) skewX(-22deg); }}
    }}

    @keyframes ieee-flow {{
      0%   {{ background-position: 0% 50%; }}
      100% {{ background-position: 200% 50%; }}
    }}

    @keyframes ieee-fade-up {{
      from {{ opacity: 0; transform: translateY(10px); }}
      to   {{ opacity: 1; transform: none; }} /* Avoids lingering stacking contexts */
    }}

    @keyframes ieee-hint-open {{
      from {{ opacity: 0; transform: translateY(-4px); }}
      to   {{ opacity: 1; transform: none; }}
    }}

    @keyframes ieee-pulse-dot {{
      0%   {{ box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.7); }}
      70%  {{ box-shadow: 0 0 0 9px rgba(52, 211, 153, 0); }}
      100% {{ box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); }}
    }}

    /* --- Hero banner: occasional light sheen + gently floating logo --- */
    .ieee-hero {{
      position: relative !important;
      overflow: hidden !important;
      animation: ieee-fade-up 0.45s ease-out both;
    }}
    .ieee-hero::after {{
      content: "";
      position: absolute;
      top: 0;
      left: 0;
      width: 36%;
      height: 100%;
      background: linear-gradient(
        90deg,
        transparent 0%,
        rgba(125, 211, 252, 0.08) 50%,
        transparent 100%
      );
      pointer-events: none;
      animation: ieee-sheen 9s ease-in-out infinite;
    }}
    .ieee-logo {{
      animation: ieee-float 4.5s ease-in-out infinite;
      transition: scale 0.25s ease, filter 0.25s ease;
      will-change: transform, filter;
    }}
    .ieee-logo:hover {{
      animation-play-state: paused;
      scale: 1.05;
      filter: drop-shadow(0 0 26px rgba(56, 189, 248, 0.85)) !important;
    }}

    /* --- Cards & callouts: smooth fade-in + gentle hover lift & glow --- */
    .ieee-card,
    .ieee-callout,
    .ieee-section-bar {{
      animation: ieee-fade-up 0.4s ease-out both;
      transition: transform 0.2s ease, box-shadow 0.22s ease, border-color 0.22s ease;
    }}
    .ieee-card-theory:hover {{
      transform: translateY(-2px);
      border-color: rgba(56, 189, 248, 0.55) !important;
      border-left-color: {C["cyan"]} !important;
      box-shadow: 0 12px 28px rgba(0, 0, 0, 0.36), 0 0 18px rgba(56, 189, 248, 0.12) !important;
    }}
    .ieee-card-code:hover {{
      transform: translateY(-2px);
      border-color: rgba(37, 137, 245, 0.65) !important;
      border-left-color: {C["brand_blue_bright"]} !important;
      box-shadow: 0 12px 28px rgba(0, 0, 0, 0.36), 0 0 18px rgba(37, 137, 245, 0.14) !important;
    }}
    .ieee-callout:hover {{
      transform: translateY(-1px);
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.32) !important;
    }}

    /* --- Progress bar & footer divider: slow glowing shimmer --- */
    .ieee-progress-fill {{
      background: linear-gradient(
        90deg,
        {C["brand_blue"]} 0%,
        {C["cyan"]} 45%,
        {C["cyan_bright"]} 55%,
        {C["brand_blue"]} 100%
      ) !important;
      background-size: 200% 100% !important;
      animation: ieee-flow 3.8s linear infinite;
    }}
    .ieee-footer-line {{
      background: linear-gradient(
        90deg,
        transparent 0%,
        {C["brand_blue"]} 25%,
        {C["cyan"]} 50%,
        {C["brand_blue"]} 75%,
        transparent 100%
      ) !important;
      background-size: 200% 100% !important;
      animation: ieee-flow 6s linear infinite;
    }}

    /* --- Collapsible hints: rotating arrow + smooth fade reveal --- */
    .ieee-hint summary {{
      transition: color 0.15s ease;
      list-style: none;
    }}
    .ieee-hint summary::-webkit-details-marker {{ display: none; }}
    .ieee-hint summary::before {{
      content: "▸";
      display: inline-block;
      margin-right: 8px;
      transition: transform 0.2s ease;
    }}
    .ieee-hint[open] summary::before {{
      transform: rotate(90deg);
    }}
    .ieee-hint summary:hover {{
      color: {C["text"]} !important;
    }}
    .ieee-hint[open] .ieee-hint-body {{
      animation: ieee-hint-open 0.22s ease-out both;
    }}

    /* --- Code cells & student answer pads: responsive hover states --- */
    .jp-CodeCell:not(.jp-mod-active) .jp-InputArea-editor:hover {{
      border-color: rgba(56, 189, 248, 0.4) !important;
    }}
    .jp-RenderedHTMLCommon blockquote {{
      transition: border-color 0.2s ease, background-color 0.2s ease;
      cursor: text;
    }}
    .jp-RenderedHTMLCommon blockquote:hover {{
      background: #162542 !important;
      border-left-color: {C["cyan_bright"]} !important;
    }}

    /* --- Pulsing green status dot (works in Jupyter AND Colab!) --- */
    .ieee-status-dot {{
      animation: ieee-pulse-dot 2s infinite;
    }}

    /* --- Accessibility: respect OS "Reduce motion" setting --- */
    @media (prefers-reduced-motion: reduce) {{
      .ieee-hero, .ieee-hero::after, .ieee-logo,
      .ieee-card, .ieee-callout, .ieee-section-bar,
      .ieee-progress-fill, .ieee-footer-line,
      .ieee-hint[open] .ieee-hint-body, .ieee-status-dot {{
        animation: none !important;
        transition: none !important;
      }}
      .ieee-card:hover, .ieee-callout:hover, .ieee-logo:hover {{
        transform: none !important;
        scale: 1 !important;
      }}
    }}
</style>
"""))

display(HTML(f"""
<div style="display:inline-flex; align-items:center; gap:10px; background:{C["surface"]}; border:1px solid {C["success"]}; border-radius:999px; padding:6px 14px; font-family:{FONT_SANS}; font-size:13px; color:{C["text_body"]};">
  <span class="ieee-status-dot" style="display:inline-block; width:8px; height:8px; border-radius:50%; background:{C["success"]}; box-shadow:0 0 8px {C["success"]};"></span>
  <span><strong style="color:{C["text"]};">IEEE Theme Loaded</strong> &nbsp;•&nbsp; Python {{py_ver}}</span>
</div>
"""))
'''
