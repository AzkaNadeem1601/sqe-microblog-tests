"""Runs the Microblog Flask app in a background thread for Selenium tests."""
import threading

from werkzeug.serving import make_server


class LiveServer:
    def __init__(self, flask_app, host: str = "127.0.0.1", port: int = 0):
        self.app = flask_app
        # port=0 lets the OS pick a free port, so parallel runs never clash
        self._server = make_server(host, port, flask_app, threaded=True)
        self.host = host
        self.port = self._server.server_port
        self._thread = threading.Thread(
            target=self._server.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.port}"

    def start(self) -> "LiveServer":
        self._thread.start()
        return self

    def stop(self) -> None:
        self._server.shutdown()
        self._thread.join(timeout=5)
