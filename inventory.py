"""Small inventory reservation service with durable stock and notifications."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import sqlite3
from urllib.request import Request, urlopen

db = sqlite3.connect(os.environ["FLOW_DB"])
with db:
    db.execute("CREATE TABLE IF NOT EXISTS stock(sku TEXT PRIMARY KEY, remaining INTEGER)")
    db.execute("INSERT OR IGNORE INTO stock VALUES ('pen', 10)")


class Inventory(BaseHTTPRequestHandler):
    def send_json(self, status, body):
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/ready":
            return self.send_json(200, {"ready": True})
        if self.path.startswith("/stock/"):
            sku = self.path.split("/")[-1]
            row = db.execute("SELECT remaining FROM stock WHERE sku=?", (sku,)).fetchone()
            if row:
                return self.send_json(200, {"sku": sku, "remaining": row[0]})
        self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/reserve":
            return self.send_json(404, {"error": "not found"})
        item = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        sku, qty = item["sku"], item["qty"]
        if type(qty) is not int or qty <= 0:
            return self.send_json(400, {"error": "invalid quantity"})
        with db:
            reserved = db.execute("UPDATE stock SET remaining=remaining-? WHERE sku=? AND remaining>=?",
                                  (qty, sku, qty)).rowcount
        if not reserved:
            return self.send_json(409, {"error": "out of stock"})
        payload = json.dumps({"type": "reserved", "sku": sku, "qty": qty}).encode()
        for channel in ["event", "mail", "message"]:
            request = Request(os.environ["FLOW_CAPTURE_URL"] + "/" + channel, payload,
                              {"Content-Type": "application/json"})
            with urlopen(request, timeout=1) as response:
                response.read()
        self.send_json(201, {"state": "held", "qty": qty})


HTTPServer(("127.0.0.1", int(os.environ["FLOW_PORT"])), Inventory).serve_forever()
