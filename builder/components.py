"""
Reusable dark-theme HTML/CSS UI blocks for notebook Markdown cells.

Why inline CSS?
  Google Colab strips `<style>` blocks inside Markdown cells, so every color,
  padding, border, and font must be written directly inside `style="..."`.

Edit THIS file whenever you want to tweak spacing, corner radii, badge text,
or add a new card layout (e.g., a quiz table or comparison box).
"""

from __future__ import annotations

import html
import re
from urllib.parse import quote

from builder.theme import COLORS as C
from builder.theme import FONT_MONO, FONT_SANS, load_logo_src

# Mini-parser patterns used by `_md_inline()` below
_CODE_RE = re.compile(r"`([^`]+)`")        # Matches `inline code`
_BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")  # Matches **bold text**


# =============================================================================
# INTERNAL HELPERS
# =============================================================================
def _md_inline(text: str) -> str:
    """
    Convert simple Markdown inside HTML cards.

    Notebook renderers ignore Markdown syntax inside raw `<div>` tags, so this
    helper lets you keep writing `code`, **bold**, and line breaks naturally.
    HTML characters like `<` and `>` are escaped first so code like `a < b`
    doesn't get mistaken for an HTML tag.
    """
    escaped = html.escape(text.strip())

    # Replace `backticks` with a styled dark monospace pill
    escaped = _CODE_RE.sub(
        lambda m: (
            f'<code style="background:{C["canvas"]}; color:{C["cyan"]}; '
            f'padding:2px 6px; border-radius:4px; border:1px solid {C["border"]}; '
            f'font-family:{FONT_MONO}; font-size:0.9em;">{m.group(1)}</code>'
        ),
        escaped,
    )

    # Replace **asterisks** with bright bold text
    escaped = _BOLD_RE.sub(
        lambda m: f'<strong style="color:{C["text"]};">{m.group(1)}</strong>',
        escaped,
    )

    # Turn plain line breaks into HTML <br> tags
    return escaped.replace("\n", "<br>")


def _pill(label: str, color: str) -> str:
    """Small rounded tag shown before card titles (e.g., THEORY, CODE, WARM-UP)."""
    return (
        f'<span style="display:inline-block; font-size:11px; font-weight:700; '
        f'letter-spacing:0.8px; text-transform:uppercase; color:{color}; '
        f'background:{C["canvas"]}; border:1px solid {color}; '
        f'padding:2px 9px; border-radius:999px; margin-right:6px;">'
        f"{html.escape(label)}</span>"
    )


def _shield_badge(label: str, message: str, color_hex: str) -> str:
    """Generate an SVG badge from shields.io matching a hex color from theme.py."""
    hex_clean = color_hex.lstrip("#")
    url = (
        f"https://img.shields.io/badge/"
        f"{quote(label)}-{quote(message)}-{hex_clean}?style=flat-square"
    )
    return (
        f'<img src="{url}" alt="{html.escape(label)}: {html.escape(message)}" '
        f'style="margin-right:6px; vertical-align:middle;">'
    )


# =============================================================================
# PUBLIC COMPONENTS (called by SessionBuilder in session_api.py)
# =============================================================================
def hero_banner(
    session_number: int,
    title: str,
    subtitle: str,
    mode: str = "starter",
    colab_url: str | None = None,
) -> str:
    """Top gradient banner containing the title, badges, and global IEEE logo."""
    logo_src, _ = load_logo_src()

    # Tweak `height:72px` below to resize the logo inside the banner.
    # If your SVG lacks a `viewBox`, replace `width:auto` with a fixed pixel width.
    logo_html = (
        f'<img src="{html.escape(logo_src, quote=True)}" '
        f'alt="IEEE El-Shorouk Academy" '
        f'width="180" '
        f'style="width:180px; height:auto; max-width:none; display:block; margin-left:20px;">'
        if logo_src
        else ""
    )

    mode_label = "STARTER" if mode == "starter" else "SOLUTIONS"
    mode_color = C["brand_blue"] if mode == "starter" else C["success"]

    badges = "".join(
        [
            _shield_badge("Session", f"{session_number:02d}", C["brand_blue"]),
            _shield_badge("Python", "3.11+", C["brand_navy"]),
            _shield_badge("Edition", mode_label, mode_color),
        ]
    )

    # Optionally append a clickable "Open in Colab" badge (shown on starter copy)
    if colab_url:
        badges += (
            f'<a href="{html.escape(colab_url, quote=True)}" target="_blank" '
            f'style="text-decoration:none;">'
            f'<img src="https://colab.research.google.com/assets/colab-badge.svg" '
            f'alt="Open In Colab" style="vertical-align:middle;"></a>'
        )

    # Uses a borderless <table> instead of CSS flexbox so the logo stays
    # right-aligned reliably in both Google Colab and older Jupyter versions.
    return f"""<div style="background:linear-gradient(135deg, {C["canvas"]} 0%, {C["brand_navy"]} 62%, {C["brand_blue"]} 100%); border:1px solid {C["brand_blue"]}; border-radius:14px; padding:26px 30px; color:{C["text"]}; font-family:{FONT_SANS};">
  <table style="width:100%; border-collapse:collapse; border:none; background:transparent;">
    <tr style="background:transparent;">
      <td style="border:none; vertical-align:middle; padding:0; text-align:left; background:transparent;">
        <div style="font-size:12px; font-weight:700; letter-spacing:1.6px; text-transform:uppercase; color:{C["cyan"]};">
          IEEE El-Shorouk Academy • Python Workshop
        </div>
        <div style="font-size:28px; font-weight:800; margin:6px 0 4px 0; color:{C["text"]};">
          Session {session_number}: {html.escape(title)}
        </div>
        <div style="font-size:14px; color:{C["muted"]}; margin-bottom:14px;">
          {html.escape(subtitle)}
        </div>
        <div>{badges}</div>
      </td>
      <td style="border:none; vertical-align:middle; text-align:right; padding:0; width:200px; background:transparent;">
        {logo_html}
      </td>
    </tr>
  </table>
</div>"""


def section_header(number: int, title: str, subtitle: str = "") -> str:
    """
    Section divider with a native Markdown `##` heading above it.
    Keeping the `##` ensures JupyterLab and Colab automatically add the
    section to their collapsible sidebar Table of Contents.
    """
    sub_html = (
        f'<div style="font-size:13px; color:{C["muted"]}; margin-top:4px;">{html.escape(subtitle)}</div>'
        if subtitle
        else ""
    )
    return (
        f"## Part {number}: {title}\n\n"
        f'<div style="border-left:4px solid {C["cyan"]}; background:{C["surface"]}; '
        f'padding:10px 16px; border-radius:0 8px 8px 0; font-family:{FONT_SANS}; '
        f'border-top:1px solid {C["border"]}; border-right:1px solid {C["border"]}; '
        f'border-bottom:1px solid {C["border"]};">\n'
        f'  <div style="font-size:12px; font-weight:700; letter-spacing:1.2px; '
        f'text-transform:uppercase; color:{C["cyan"]};">Section {number:02d} • {html.escape(title)}</div>\n'
        f"  {sub_html}\n"
        f"</div>"
    )


def callout(title: str, body: str, kind: str = "info") -> str:
    """
    Highlighted note box for instructions, tips, warnings, or mini-projects.
    Valid `kind` values: "info" | "warning" | "success" | "project".
    """
    accent_map = {
        "info": C["brand_blue"],
        "warning": C["warning"],
        "success": C["success"],
        "project": C["purple"],
    }
    accent = accent_map.get(kind, C["brand_blue"])
    return f"""<div style="background:{C["surface"]}; border:1px solid {C["border"]}; border-left:4px solid {accent}; border-radius:8px; padding:14px 18px; color:{C["text"]}; font-family:{FONT_SANS}; font-size:14px; line-height:1.6;">
  <div style="font-weight:700; color:{accent}; margin-bottom:6px; font-size:15px;">{html.escape(title)}</div>
  <div style="color:{C["text"]};">{_md_inline(body)}</div>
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
    Card for conceptual, predict-the-output, or spot-the-bug questions.
    In `solutions` mode, appends a green "Model Answer" box inside the card.
    """
    code_html = ""
    if code:
        escaped_code = html.escape(code.strip("\n"))
        code_html = (
            f'<pre style="background:{C["canvas"]}; color:{C["text"]}; '
            f'border:1px solid {C["border"]}; border-radius:6px; padding:12px 14px; '
            f'margin:12px 0; overflow-x:auto; font-family:{FONT_MONO}; font-size:13px; '
            f'line-height:1.5;"><code>{escaped_code}</code></pre>'
        )

    answer_html = ""
    if mode == "solutions" and solution:
        answer_html = (
            f'<div style="background:{C["surface_alt"]}; border-left:3px solid {C["success"]}; '
            f'border-radius:0 6px 6px 0; padding:10px 14px; margin-top:12px;">'
            f'<div style="font-size:12px; font-weight:700; color:{C["success"]}; '
            f'text-transform:uppercase; margin-bottom:4px;">Model Answer</div>'
            f'<div style="color:{C["text"]};">{_md_inline(solution)}</div></div>'
        )

    return f"""<div style="background:{C["surface"]}; border:1px solid {C["border"]}; border-left:4px solid {C["cyan"]}; border-radius:8px; padding:16px 20px; color:{C["text"]}; font-family:{FONT_SANS}; font-size:14px; line-height:1.6;">
  <div style="margin-bottom:8px;">
    {_pill("Theory", C["cyan"])}
    <strong style="font-size:16px; color:{C["text"]};">{html.escape(number)} — {html.escape(title)}</strong>
  </div>
  <div>{_md_inline(prompt)}</div>
  {code_html}
  {answer_html}
</div>"""


def exercise_card(
    number: str,
    title: str,
    prompt: str,
    difficulty: str = "Practice",
    hint: str | None = None,
) -> str:
    """
    Card for coding exercises, with an optional collapsible `<details>` hint.
    `<details>` works natively in both JupyterLab and Google Colab with no JS.
    """
    diff_colors = {
        "Warm-up": C["success"],
        "Practice": C["brand_blue"],
        "Challenge": C["purple"],
    }
    diff_color = diff_colors.get(difficulty, C["brand_blue"])

    hint_html = ""
    if hint:
        hint_html = (
            f'<details style="margin-top:12px; background:{C["surface_alt"]}; '
            f'border:1px solid {C["border"]}; border-radius:6px; padding:8px 12px;">'
            f'<summary style="cursor:pointer; font-weight:700; color:{C["warning"]}; font-size:13px;">'
            f"Click for a hint</summary>"
            f'<div style="margin-top:6px; color:{C["text"]}; font-size:13px;">{_md_inline(hint)}</div>'
            f"</details>"
        )

    return f"""<div style="background:{C["surface"]}; border:1px solid {C["border"]}; border-left:4px solid {C["brand_blue"]}; border-radius:8px; padding:16px 20px; color:{C["text"]}; font-family:{FONT_SANS}; font-size:14px; line-height:1.6;">
  <div style="margin-bottom:8px;">
    {_pill("Code", C["brand_blue"])}
    {_pill(difficulty, diff_color)}
    <strong style="font-size:16px; color:{C["text"]};">{html.escape(number)} — {html.escape(title)}</strong>
  </div>
  <div>{_md_inline(prompt)}</div>
  {hint_html}
</div>"""


def footer(
    session_number: int,
    note: str = "IEEE El-Shorouk Academy Student Branch • Python Workshop",
) -> str:
    """Centered dark bar placed at the bottom of the notebook."""
    return (
        f'<div style="background:{C["canvas"]}; border:1px solid {C["border"]}; '
        f'border-top:2px solid {C["brand_blue"]}; border-radius:8px; padding:14px 20px; '
        f'text-align:center; color:{C["muted"]}; font-family:{FONT_SANS}; font-size:12px; margin-top:20px;">'
        f"{html.escape(note)} • Session {session_number:02d}"
        f"</div>"
    )
