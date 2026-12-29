"""Browser-based stand-in for the parts of rpi-rgb-led-matrix the display uses."""
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screen.html")


class RGBMatrixOptions:
    # Library defaults; hardware-only options are accepted and ignored
    rows = 32
    cols = 32
    chain_length = 1
    parallel = 1


class FrameCanvas:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.Clear()

    def Clear(self):
        self.pixels = bytearray(self.width * self.height * 3)

    def SetPixel(self, x, y, red, green, blue):
        if 0 <= x < self.width and 0 <= y < self.height:
            offset = (y * self.width + x) * 3
            self.pixels[offset:offset + 3] = bytearray((red, green, blue))


class RGBMatrix:
    def __init__(self, options):
        self.width = options.cols * options.chain_length
        self.height = options.rows * options.parallel
        self._active = self.CreateFrameCanvas()
        server = HTTPServer(("0.0.0.0", 8080), self._handler())
        thread = threading.Thread(target=server.serve_forever)
        thread.daemon = True
        thread.start()

    @property
    def pixels(self):
        return self._active.pixels

    def Clear(self):
        self._active.Clear()

    def SetPixel(self, x, y, red, green, blue):
        self._active.SetPixel(x, y, red, green, blue)

    def CreateFrameCanvas(self):
        return FrameCanvas(self.width, self.height)

    def SwapOnVSync(self, canvas):
        previous, self._active = self._active, canvas
        return previous

    def _handler(self):
        matrix = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == "/":
                    with open(PAGE, "rb") as f:
                        body, content_type = f.read(), "text/html; charset=utf-8"
                elif self.path == "/frame":
                    body, content_type = bytes(matrix.pixels), "application/octet-stream"
                else:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Matrix-Width", str(matrix.width))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        return Handler
