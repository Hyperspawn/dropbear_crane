"""Serve the viewer on this PC only (127.0.0.1).

    python tools/serve.py            # then open http://localhost:8014
    python tools/serve.py --quest    # also forwards the port to a Quest on USB (adb reverse): open the same address there

Types are set here, not taken from the Windows registry, which can map .js to text/plain (browsers refuse that for modules).
"""
from __future__ import annotations

import argparse
import functools
import http.server
import shutil
import subprocess
from pathlib import Path

VIEWER = Path(__file__).resolve().parents[1] / "viewer"
TYPES = {".js": "text/javascript", ".json": "application/json", ".glb": "model/gltf-binary", ".woff2": "font/woff2",
         ".html": "text/html", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".txt": "text/plain"}


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = TYPES

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, format, *args):  # noqa: A002 (quiet)
        pass


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8014)
    ap.add_argument("--quest", action="store_true", help="adb reverse the port to a Quest on USB")
    args = ap.parse_args()
    if args.quest:
        adb = shutil.which("adb")
        if not adb:
            print("adb not found on PATH (Android platform-tools)")
            return 1
        subprocess.run([adb, "reverse", f"tcp:{args.port}", f"tcp:{args.port}"], check=True)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), functools.partial(Handler, directory=str(VIEWER)))
    print(f"http://localhost:{args.port}")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
