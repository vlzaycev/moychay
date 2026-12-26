"""Local test server: serves the site folder on the given port.
Same as `python3 -m http.server`, but with a longer connection queue: the default (5) drops connections under parallel tests."""
import functools, http.server, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 256


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


Server(('', int(sys.argv[1])), functools.partial(Quiet, directory=ROOT)).serve_forever()
