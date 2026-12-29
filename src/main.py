from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
import html
import os
import socket

APP_NAME = os.getenv("APP_NAME", "hn-app-py")
APP_VERSION = os.getenv("APP_VERSION", "dev")

HOME_TEMPLATE = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{app_name}</title>
  <style>
    :root {{ color-scheme: dark; font-family: ui-sans-serif, system-ui, sans-serif; }}
    body {{ margin: 0; min-height: 100vh; display: grid; place-items: center; background: #0f172a; color: #e2e8f0; }}
    main {{ max-width: 540px; width: calc(100% - 2rem); padding: 2rem; border: 1px solid #334155; border-radius: 12px; background: #1e293b; }}
    h1 {{ margin: 0 0 .5rem; font-size: 1.5rem; }}
    p {{ margin: 0 0 1.25rem; color: #94a3b8; }}
    dl {{ display: grid; grid-template-columns: auto 1fr; gap: .5rem 1rem; margin: 0; font-family: ui-monospace, monospace; font-size: .9rem; }}
    dt {{ color: #94a3b8; }}
    dd {{ margin: 0; word-break: break-all; }}
    .badge {{ display: inline-block; padding: .2rem .55rem; border-radius: 999px; background: #064e3b; color: #6ee7b7; font-size: .8rem; }}
  </style>
</head>
<body>
  <main>
    <span class="badge">OK</span>
    <h1>{app_name}</h1>
    <p>Servidor HTTP activo para pruebas locales, contenedores y Kubernetes.</p>
    <dl>
      <dt>Versión</dt><dd>{version}</dd>
      <dt>Host</dt><dd>{hostname}</dd>
      <dt>Ruta</dt><dd>{path}</dd>
      <dt>UTC</dt><dd>{now}</dd>
    </dl>
  </main>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send_bytes(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]

        if path == "/healthz":
            self._send_bytes(200, "text/plain; charset=utf-8", b"ok\n")
            return

        if path in ("/", "/index.html"):
            page = HOME_TEMPLATE.format(
                app_name=html.escape(APP_NAME),
                version=html.escape(APP_VERSION),
                hostname=html.escape(socket.gethostname()),
                path=html.escape(path),
                now=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            )
            self._send_bytes(200, "text/html; charset=utf-8", page.encode("utf-8"))
            return

        self._send_bytes(404, "text/plain; charset=utf-8", b"No encontrado12\n")

    def log_message(self, format: str, *args) -> None:
        print(f"{self.address_string()} - {format % args}", flush=True)


if __name__ == "__main__":
    host, port = "0.0.0.0", 8080
    server = HTTPServer((host, port), Handler)
    print(f"{APP_NAME} escuchando en http://{host}:{port}", flush=True)
    server.serve_forever()