import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = "apsr_test"
VALUES = {"DB_URL": "postgres://db", "API_KEY": "k"}


class Stub:
    def __init__(self):
        self.requests: list[tuple[str, str]] = []
        self.script: list[int] = []
        self.redirect = False
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                return None

            def do_GET(self):
                auth = self.headers.get("Authorization", "")
                stub.requests.append((self.path, auth))

                if stub.redirect:
                    self.send_response(302)
                    self.send_header("Location", "http://127.0.0.1:1/x")
                    self.end_headers()

                    return None

                if stub.script:
                    return self._reply(stub.script.pop(0), {"detail": "x"})

                if auth != f"Bearer {TOKEN}":
                    return self._reply(401, {"detail": "no"})

                prefix = "/api/v1/runtime/secrets"

                if self.path == prefix:
                    return self._reply(200, self._body(VALUES))

                name = self.path[len(prefix) + 1 :]

                if name in VALUES:
                    return self._reply(200, self._body({name: VALUES[name]}))

                return self._reply(404, {"detail": "none"})

            def _body(self, values):
                return {
                    "app_id": "a",
                    "scope": "prod",
                    "items": [
                        {"name": k, "version": 1, "value": v}
                        for k, v in values.items()
                    ],
                }

            def _reply(self, status, body):
                data = json.dumps(body).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        self.thread = threading.Thread(
            target=self.server.serve_forever, daemon=True
        )

    def start(self):
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
