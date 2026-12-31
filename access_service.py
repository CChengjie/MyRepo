from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os

accounts = {'user0': 'editor', 'user1': 'auditor'}
permissions = {('PATCH', '/records/9'): ['editor', 'auditor']}


class Access(BaseHTTPRequestHandler):
    def reply(self, code, role):
        self.send_response(code)
        self.end_headers()
        self.wfile.write(json.dumps(dict(role=role)).encode())

    def do_GET(self):
        self.reply(200 if self.path == "/ready" else 404, None)

    def do_PATCH(self):
        account = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["account"]
        role = accounts.get(account)
        if role == "editor":
            self.close_connection = True
            return
        allowed = role in permissions.get((self.command, self.path), [])
        self.reply(200 if allowed else 403, role)


HTTPServer(("127.0.0.1", int(os.environ["FLOW_PORT"])), Access).serve_forever()
