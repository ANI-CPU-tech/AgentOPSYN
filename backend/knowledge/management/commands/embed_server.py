"""6.2: one process holds the only copy of the search model and embeds for everyone.

Run: python manage.py embed_server [--port 8001]
Only for the internal Docker network: it has no sign-in, so never publish its port.
"""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from django.core.management.base import BaseCommand

MAX_BODY = 4 * 1024 * 1024
MAX_TEXTS = 256


class Handler(BaseHTTPRequestHandler):
    model = None
    lock = threading.Lock()  # One encode at a time keeps memory flat.

    def _send(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/health":
            return self._send(404, {"detail": "Not found."})
        return self._send(200 if Handler.model else 503, {"ready": bool(Handler.model)})

    def do_POST(self):
        if self.path != "/embed":
            return self._send(404, {"detail": "Not found."})
        if Handler.model is None:
            return self._send(503, {"detail": "The search model is still loading."})
        size = int(self.headers.get("Content-Length") or 0)
        if size <= 0 or size > MAX_BODY:
            return self._send(413, {"detail": "Body is empty or too large."})
        try:
            data = json.loads(self.rfile.read(size))
            texts = data["texts"]
            if not isinstance(texts, list) or not texts or len(texts) > MAX_TEXTS:
                raise ValueError
            texts = [str(t) for t in texts]
            batch = max(1, min(int(data.get("batch_size", 16)), 64))
        except (ValueError, KeyError, TypeError):
            return self._send(400, {"detail": f"Send {{\"texts\": [...]}} with 1 to {MAX_TEXTS} texts."})
        with Handler.lock:
            vectors = Handler.model.encode(texts, batch_size=batch, show_progress_bar=False)
        return self._send(200, {"vectors": [list(map(float, v)) for v in vectors]})

    def log_message(self, *args):
        pass  # Texts are company data; do not log requests.


class Command(BaseCommand):
    help = "Serve the search model to web, worker and agent (6.2)."

    def add_arguments(self, parser):
        parser.add_argument("--port", type=int, default=8001)

    def handle(self, *args, port, **options):
        from knowledge import tasks

        server = ThreadingHTTPServer(("0.0.0.0", port), Handler)

        def load():
            Handler.model = tasks._load()
            self.stdout.write("Search model loaded.")

        # Answer /health (503) while the first download runs.
        threading.Thread(target=load, daemon=True).start()
        self.stdout.write(f"Search service on port {port}.")
        server.serve_forever()
