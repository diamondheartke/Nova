# # nova_ai/modules/output/sciter_ui.py

"""
Nova Sciter UI Renderer

The idea behind this module is simple:
- Create a clean UI without relying on convectional browsers.
- Have a manageable UI renderer for Nova

This module provides a lightweight desktop interface using the Sciter
HTML/CSS rendering engine.
"""

from pathlib import Path
import importlib
import os

SCITER_DLL_DIR = (
    Path(__file__).resolve().parents[3]
    / "dependencies"
    / "sciter"
)

if not (SCITER_DLL_DIR / "sciter.dll").is_file():
    raise FileNotFoundError(
        "Sciter DLL not found: {}".format(SCITER_DLL_DIR)
    )

os.environ["PATH"] = (
    str(SCITER_DLL_DIR)
    + os.pathsep
    + os.environ.get("PATH", "")
)

class UI:
    def __init__(self, is_main: bool = True, universal_theme: bool = True) -> None:
        try:
            self.sciter = importlib.import_module("sciter")
        except ImportError as exc:
            raise RuntimeError(
                "PySciter is not installed. "
                "Install it using: python -m pip install PySciter"
            ) from exc

        self.window = self.sciter.Window(
            ismain=is_main,
            uni_theme=universal_theme
        )

        self.loaded = False

    def load(self, html_file: str) -> None:
        """Load an HTML file into the Sciter window."""

        path = Path(html_file).resolve()

        if not path.is_file():
            raise FileNotFoundError(
                "UI file not found: {}".format(path)
            )

        self.window.load_file(str(path))
        self.loaded = True

    def run(self) -> None:
        """Start the Sciter event loop."""

        if not self.loaded:
            raise RuntimeError(
                "No UI document has been loaded."
            )

        self.window.expand()
        self.window.run_app()

    def render(self, html_file: str) -> None:
        """Load and display an HTML document."""

        self.load(html_file)
        self.run()