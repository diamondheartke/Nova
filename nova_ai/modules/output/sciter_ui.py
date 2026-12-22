
# nova_ai/modules/output/sciter_ui.py

from pathlib import Path

import requests
import importlib
import os


SCITER_DLL_DIR = (
    Path(__file__).resolve().parents[3]
    / "dependencies"
    / "sciter"
)

if not (SCITER_DLL_DIR / "sciter.dll").is_file():
    raise FileNotFoundError(
        f"Sciter DLL not found: {SCITER_DLL_DIR}"
    )

os.environ["PATH"] = (
    str(SCITER_DLL_DIR)
    + os.pathsep
    + os.environ.get("PATH", "")
)


class UI:

    def __init__(
        self,
        is_main=True,
        universal_theme=True
    ):

        try:
            self.sciter = importlib.import_module("sciter")
        except ImportError as exc:
            raise RuntimeError(
                "PySciter is not installed."
            ) from exc

        self.window = self.sciter.Window(
            ismain=is_main,
            uni_theme=universal_theme
        )

        self.loaded = False

    def load(self, url: str) -> None:

        response = requests.get(url, timeout=15)
        response.raise_for_status()

        content = response.content

        self.window.load_html(
            content,
            response.url
        )

        self.loaded = True

    def render(self, html_file: str):

        path = Path(html_file).resolve()

        if not path.is_file():
            raise FileNotFoundError(path)

        self.load(str(path))

    def run(self):

        if not self.loaded:
            raise RuntimeError(
                "No UI document has been loaded."
            )

        self.window.expand()
        self.window.run_app()
