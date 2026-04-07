import http.server
import os

PORT = 8080
SERVE_DIR = os.path.join(os.path.dirname(__file__), "output_demo")


class CORSRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=SERVE_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        print(f"[{self.address_string()}] {format % args}")


if __name__ == "__main__":
    with http.server.HTTPServer(("", PORT), CORSRequestHandler) as httpd:
        print(f"Servidor corriendo en http://localhost:{PORT}")
        print(f"Sirviendo archivos desde: {SERVE_DIR}")
        print(f"URL del .dzi: http://localhost:{PORT}/CMU-1.dzi")
        print("Presiona Ctrl+C para detener.")
        httpd.serve_forever()
