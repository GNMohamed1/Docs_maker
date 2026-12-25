"""
High-level API (`SessionBuilder`) used inside `sessions/session_XX.py`.

How it works:
  1. You describe a session ONCE using methods like `.section()`, `.theory()`,
     and `.exercise()`. Each call stores a lightweight `(kind, data)` tuple.
  2. Calling `.to_notebook(mode="starter")` outputs the student sheet.
  3. Calling `.to_notebook(mode="solutions")` outputs the instructor sheet.

Edit THIS file if you want to add a new block type or change how cells are
generated (for example, adding metadata tags or changing the answer prompt).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import nbformat
from nbformat import NotebookNode
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

from builder import components as ui


@dataclass
class SessionBuilder:
    session_number: int
    title: str
    subtitle: str
    colab_url: str | None = None  # Optional link for the "Open in Colab" badge

    # Internal queue of recorded blocks, in the exact order they will appear
    _items: list[tuple[str, dict[str, Any]]] = field(default_factory=list, init=False)

    def __post_init__(self) -> None:
        # Always insert the hero banner as the very first cell
        self._items.append(("hero", {}))

    # --- Content-recording methods (used in sessions/session_XX.py) ----------

    def section(self, number: int, title: str, subtitle: str = "") -> None:
        """Add a numbered section heading (appears in the sidebar Table of Contents)."""
        self._items.append(("section", {"number": number, "title": title, "subtitle": subtitle}))

    def callout(self, title: str, body: str, kind: str = "info") -> None:
        """Add a styled callout box (`kind`: info | warning | success | project)."""
        self._items.append(("callout", {"title": title, "body": body, "kind": kind}))

    def markdown(self, source: str) -> None:
        """Add a raw Markdown cell (useful for tables, lists, or custom notes)."""
        self._items.append(("markdown", {"source": source.strip()}))

    def code(self, starter: str, solution: str | None = None) -> None:
        """Add a standalone code cell (falls back to `starter` if no solution is given)."""
        self._items.append(
            ("code", {"starter": starter.strip("\n"), "solution": (solution or starter).strip("\n")})
        )

    def theory(
        self,
        number: str,
        title: str,
        prompt: str,
        code: str | None = None,
        solution: str | None = None,
    ) -> None:
        """
        Add a theory question.
          - starter mode   : shows the question card + a blank answer cell below it.
          - solutions mode : shows the question card with the Model Answer embedded.
        """
        self._items.append(
            (
                "theory",
                {
                    "number": number,
                    "title": title,
                    "prompt": prompt,
                    "code": code,
                    "solution": solution,
                },
            )
        )

    def exercise(
        self,
        number: str,
        title: str,
        prompt: str,
        starter: str,
        solution: str,
        tests: str | None = None,
        hint: str | None = None,
        difficulty: str = "Practice",
    ) -> None:
        """
        Add a coding exercise.
          - Cell 1: Prompt card (with optional collapsible hint).
          - Cell 2: Code cell (`starter` or `solution` depending on build mode).
          - Cell 3: Optional `assert` test cell (included in both modes).
        """
        self._items.append(
            (
                "exercise",
                {
                    "number": number,
                    "title": title,
                    "prompt": prompt,
                    "starter": starter.strip("\n"),
                    "solution": solution.strip("\n"),
                    "tests": tests.strip("\n") if tests else None,
                    "hint": hint,
                    "difficulty": difficulty,
                },
            )
        )

    def footer(self, note: str | None = None) -> None:
        """Add the closing footer bar (uses the default branch text if omitted)."""
        kwargs = {"note": note} if note else {}
        self._items.append(("footer", kwargs))

    # --- Notebook compiler ---------------------------------------------------

    def to_notebook(self, mode: str = "starter") -> NotebookNode:
        """Convert all recorded items into a valid nbformat v4.5 NotebookNode."""
        if mode not in {"starter", "solutions"}:
            raise ValueError(f"Unsupported mode: {mode!r}. Use 'starter' or 'solutions'.")

        # Dictionary keys in .code() and .exercise() are singular ("solution")
        code_key = "solution" if mode == "solutions" else "starter"
        total_sections = sum(1 for kind, _ in self._items if kind == "section")

        cells: list[NotebookNode] = []

        for kind, data in self._items:
            if kind == "hero":
                cells.append(
                    new_markdown_cell(
                        ui.hero_banner(
                            session_number=self.session_number,
                            title=self.title,
                            subtitle=self.subtitle,
                            mode=mode,
                            # Hide the "Open in Colab" badge on the instructor solution copy
                            colab_url=self.colab_url if mode == "starter" else None,
                        )
                    )
                )
            elif kind == "section":
                cells.append(new_markdown_cell(ui.section_header(**data, total_sections=total_sections)))
            elif kind == "callout":
                cells.append(new_markdown_cell(ui.callout(**data)))
            elif kind == "markdown":
                cells.append(new_markdown_cell(data["source"]))
            elif kind == "code":
                cells.append(new_code_cell(data[code_key]))
            elif kind == "theory":
                cells.append(new_markdown_cell(ui.theory_card(**data, mode=mode)))
                # Separate editable cell so students don't accidentally break the card's HTML
                if mode == "starter":
                    cells.append(
                        new_markdown_cell(
                            "> **Your Answer:** *Double-click here to write your answer...*"
                        )
                    )
            elif kind == "exercise":
                cells.append(
                    new_markdown_cell(
                        ui.exercise_card(
                            number=data["number"],
                            title=data["title"],
                            prompt=data["prompt"],
                            difficulty=data["difficulty"],
                            hint=data["hint"],
                            has_tests=bool(data["tests"]),
                        )
                    )
                )
                cells.append(new_code_cell(data[code_key]))
                if data["tests"]:
                    cells.append(new_code_cell(data["tests"]))
            elif kind == "footer":
                cells.append(new_markdown_cell(ui.footer(self.session_number, **data)))

        # Attach standard Jupyter + Colab metadata so both runtimes pick Python 3 automatically
        nb = new_notebook(cells=cells)
        nb.nbformat = 4
        nb.nbformat_minor = 5
        nb.metadata = nbformat.from_dict(
            {
                "kernelspec": {
                    "display_name": "Python 3",
                    "language": "python",
                    "name": "python3",
                },
                "language_info": {
                    "name": "python",
                    "version": "3.11",
                },
                "colab": {
                    "name": f"session_{self.session_number:02d}_{mode}.ipynb",
                    "provenance": [],
                },
            }
        )
        return nb
