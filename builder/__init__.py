"""
Public entry point for the `builder` package.

Allows session files (like `sessions/session_01.py`) to write:
    from builder import SessionBuilder
instead of:
    from builder.session_api import SessionBuilder
"""

from builder.session_api import SessionBuilder

__all__ = ["SessionBuilder"]
