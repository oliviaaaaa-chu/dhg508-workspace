"""Serves the Week 7 game and the 3D model over plain HTTP.

    python3 server.py        then open http://localhost:8000/code/game/

Standard library only, nothing to install. No python3 on PATH? Use the
Python that ships with Blender:

    & "C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe" server.py
"""
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parents[2]      # the project folder (has code/ and artifacts/)
PORT = int(os.environ.get("PORT", 8000))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()


if __name__ == "__main__":
    print(f"serving {ROOT}")
    print(f"game:   http://localhost:{PORT}/code/game/")
    print(f"model:  http://localhost:{PORT}/artifacts/tripo-figure.glb")
    ThreadingHTTPServer(("localhost", PORT), Handler).serve_forever()
