"""Serves this folder on http://localhost:8123 (python argyle/serve.py). Python's own server refuses connections when the page asks for many pictures at once."""
import functools, http.server as h, pathlib
h.ThreadingHTTPServer.request_queue_size = 256; h.SimpleHTTPRequestHandler.protocol_version = "HTTP/1.1"; h.SimpleHTTPRequestHandler.log_message = lambda *a: None
h.ThreadingHTTPServer(("127.0.0.1", 8123), functools.partial(h.SimpleHTTPRequestHandler, directory=str(pathlib.Path(__file__).parent.parent))).serve_forever()
