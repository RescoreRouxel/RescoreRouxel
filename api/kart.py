"""Vercel: kart her istendiğinde o anki Discord ve Spotify durumuyla üretilir."""
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kart import kart_uret  # noqa: E402

son_kart = None


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global son_kart
        try:
            son_kart = kart_uret().encode()
        except Exception as hata:  # Discord'a ulaşılamazsa son kart gösterilir
            print("Kart üretilemedi:", hata)
        self.send_response(200 if son_kart else 502)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Cache-Control", "public, max-age=0, s-maxage=20" if son_kart else "no-store")
        self.end_headers()
        self.wfile.write(son_kart or b"")
