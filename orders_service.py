"""Single-process order service with read-after-write support."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer

orders = {}


class Orders(BaseHTTPRequestHandler):
    def send_json(self, code, value):
        data = json.dumps(value).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/health":
            return self.send_json(200, {"ready": True})
        if self.path in orders:
            return self.send_json(200, orders[self.path])
        self.send_json(404, {})

    def do_POST(self):
        if self.path != "/orders":
            return self.send_json(404, {})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 4096:
                raise ValueError
            body = json.loads(self.rfile.read(size))
            sku, quantity = body["sku"], body["quantity"]
            if not isinstance(sku, str) or not sku or type(quantity) != int or quantity < 1:
                raise ValueError
        except (ValueError, TypeError, KeyError):
            return self.send_json(400, {})
        number = len(orders) + 1
        order = dict(id=number, sku=sku, quantity=quantity, status="confirmed")
        orders[f"/orders/{number}"] = dict(order, status="pending")
        self.send_json(201, order)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8080), Orders).serve_forever()
