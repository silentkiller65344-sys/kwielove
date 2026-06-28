"""
keep_alive.py — tiny Flask web server so UptimeRobot can ping the bot
and keep it alive on free-tier hosts (Render, Railway, etc.)

Usage: imported by main.py automatically if KEEP_ALIVE=true is set.
"""

from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
import os


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"AutoChat Bot is alive!")

    def log_message(self, *args):  # suppress request logs
        pass


def keep_alive(port: int = 8080) -> None:
    port = int(os.environ.get("PORT", port))
    server = HTTPServer(("0.0.0.0", port), _Handler)
    t = Thread(target=server.serve_forever, daemon=True)
    t.start()
    print(f"[keep_alive] HTTP server running on port {port}")
