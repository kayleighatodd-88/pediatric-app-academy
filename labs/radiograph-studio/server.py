"""Serve Radiograph Studio and forward optional generation requests from localhost."""
import argparse
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/studio.js": ("studio.js", "text/javascript; charset=utf-8"),
    "/studio.css": ("studio.css", "text/css; charset=utf-8"),
    "/assets/neonatal-ap-demo.png": ("assets/neonatal-ap-demo.png", "image/png"),
    "/assets/newborn-lateral-schematic.png": ("assets/newborn-lateral-schematic.png", "image/png"),
    "/assets/newborn-lateral-refined.png": ("assets/newborn-lateral-refined.png", "image/png"),
}
PNG_HEADER = b"\x89PNG\r\n\x1a\n"


def generate_image(prompt, api_key, model):
    payload = {
        "model": model,
        "prompt": prompt,
        "size": "1024x1536",
        "quality": "medium",
        "output_format": "png",
    }
    request = Request(
        "https://api.openai.com/v1/images/generations",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    with urlopen(request, timeout=240) as response:
        result = json.load(response)
    image = base64.b64decode(result["data"][0]["b64_json"], validate=True)
    if not image.startswith(PNG_HEADER):
        raise ValueError("Image API response was not a PNG")
    return image


class StudioHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Case descriptions and credentials are never included in local logs.
        pass

    def respond(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def respond_json(self, status, data):
        self.respond(status, json.dumps(data).encode(), "application/json")

    def allow_local_request(self):
        port = self.server.server_port
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        if self.headers.get("Host") in hosts and (
            origin is None or origin == f"http://{self.headers.get('Host')}"
        ):
            return True
        self.respond_json(403, {"error": "Open Radiograph Studio directly on localhost."})
        return False

    def do_GET(self):
        if not self.allow_local_request():
            return
        if self.path == "/api/status":
            self.respond_json(200, {"available": bool(self.server.api_key)})
            return
        if self.path in ASSETS:
            filename, content_type = ASSETS[self.path]
            self.respond(200, (ROOT / filename).read_bytes(), content_type)
            return
        self.respond_json(404, {"error": "Page not found."})

    def do_POST(self):
        if not self.allow_local_request():
            return
        if self.path != "/api/generate":
            self.respond_json(404, {"error": "Page not found."})
            return
        if not self.server.api_key:
            self.respond_json(503, {"error": "Set OPENAI_API_KEY before starting the local server."})
            return
        if self.headers.get_content_type() != "application/json":
            self.respond_json(415, {"error": "Send a JSON case prompt."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 32000:
                raise ValueError
            data = json.loads(self.rfile.read(length))
            prompt = data.get("prompt") if isinstance(data, dict) else None
            if not isinstance(prompt, str) or not 0 < len(prompt.strip()) <= 5000:
                raise ValueError
        except ValueError:
            self.respond_json(400, {"error": "Use a case prompt of 1 to 5,000 characters."})
            return
        try:
            image = generate_image(prompt.strip(), self.server.api_key, self.server.model)
        except HTTPError as error:
            if error.code in (401, 403):
                message = "The Image API denied access. Check the key and its model permissions."
            elif error.code == 429:
                message = "The Image API reached a rate or usage limit."
            else:
                message = "The Image API could not generate an image for this request."
            self.respond_json(502, {"error": message})
            return
        except (URLError, TimeoutError, ValueError, KeyError, TypeError, IndexError):
            self.respond_json(502, {"error": "The Image API did not return a usable image."})
            return
        self.respond(200, image, "image/png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), StudioHandler) as server:
        server.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        server.model = os.getenv("RADIOGRAPH_IMAGE_MODEL", "gpt-image-2.6-flare")
        print(f"Radiograph Studio is at http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
