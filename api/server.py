import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
try:
    from .auth import is_authorized
except ImportError:
    from auth import is_authorized

# In-memory store pre-seeded for immediate standalone API testing
TRANSACTIONS_STORE = {
    1: {
        "id": 1,
        "external_tx_id": "76662021700",
        "category": "INCOMING_MONEY",
        "amount": 2000.0,
        "fee": 0.0,
        "balance_after": 2000.0,
        "currency": "RWF",
        "counterparty": "Jane Smith",
        "timestamp": "2024-05-10T16:30:51Z",
    }
}


class MoMoAPIHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, payload: dict) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _authenticate(self) -> bool:
        auth_header = self.headers.get("Authorization", "")
        if not is_authorized(auth_header):
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="MoMo SMS API"')
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"error": "Unauthorized: Invalid or missing credentials"}')
            return False
        return True

    def _parse_id(self):
        path = urlparse(self.path).path.rstrip("/")
        parts = path.split("/")
        if len(parts) == 3 and parts[1] == "transactions" and parts[2].isdigit():
            return int(parts[2])
        return None

    def do_GET(self):
        if not self._authenticate():
            return
        path = urlparse(self.path).path.rstrip("/")
        if path == "/transactions":
            self._send_json(200, {"count": len(TRANSACTIONS_STORE), "data": list(TRANSACTIONS_STORE.values())})
            return
        tx_id = self._parse_id()
        if tx_id is not None:
            record = TRANSACTIONS_STORE.get(tx_id)
            if not record:
                self._send_json(404, {"error": f"Transaction {tx_id} not found"})
                return
            self._send_json(200, record)
            return
        self._send_json(404, {"error": "Endpoint not found"})

    def do_POST(self):
        if not self._authenticate():
            return
        path = urlparse(self.path).path.rstrip("/")
        if path != "/transactions":
            self._send_json(404, {"error": "Endpoint not found"})
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Malformed JSON payload"})
            return
        new_id = max(TRANSACTIONS_STORE.keys(), default=0) + 1
        data["id"] = new_id
        TRANSACTIONS_STORE[new_id] = data
        self._send_json(201, data)

    def do_PUT(self):
        if not self._authenticate():
            return
        tx_id = self._parse_id()
        if tx_id is None or tx_id not in TRANSACTIONS_STORE:
            self._send_json(404, {"error": "Transaction not found"})
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            updates = json.loads(self.rfile.read(length).decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Malformed JSON payload"})
            return
        TRANSACTIONS_STORE[tx_id].update(updates)
        TRANSACTIONS_STORE[tx_id]["id"] = tx_id
        self._send_json(200, TRANSACTIONS_STORE[tx_id])

    def do_DELETE(self):
        if not self._authenticate():
            return
        tx_id = self._parse_id()
        if tx_id is None or tx_id not in TRANSACTIONS_STORE:
            self._send_json(404, {"error": "Transaction not found"})
            return
        deleted = TRANSACTIONS_STORE.pop(tx_id)
        self._send_json(200, {"deleted": deleted})


if __name__ == "__main__":
    port = int(os.getenv("API_PORT", "8000"))
    server = HTTPServer(("0.0.0.0", port), MoMoAPIHandler)
    print(f"MoMo SMS REST API running on http://localhost:{port}")
    server.serve_forever()

