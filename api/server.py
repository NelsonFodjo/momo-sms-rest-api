import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
try:
    from .auth import is_authorized
except ImportError:
    from auth import is_authorized

def load_transactions() -> dict:
    try:
        with open(transactions_path, "r", encoding="utf-8") as input_file:
            records = json.load(input_file)
    except FileNotFoundError:
        print(f"Warning: {transactions_path} not found. Run python3 dsa/parser.py first.")
        return {}
    except json.JSONDecodeError as exc:
        print(f"Warning: {transactions_path} is not valid JSON: {exc}")
        return {}
    return {record["id"]: record for record in records if "id" in record}


transactions_path = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "transactions.json",
)
TRANSACTIONS_STORE = load_transactions()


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

    def _save_transactions(self) -> bool:
        records = [TRANSACTIONS_STORE[key] for key in sorted(TRANSACTIONS_STORE)]
        try:
            with open(transactions_path, "w", encoding="utf-8") as output_file:
                json.dump(records, output_file, indent=2, ensure_ascii=False)
                output_file.write("\n")
            return True
        except OSError as exc:
            print(f"Error: Could not persist transactions.json: {exc}")
            return False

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
        if not self._save_transactions():
            TRANSACTIONS_STORE.pop(new_id)
            self._send_json(500, {"error": "Transaction could not be persisted"})
            return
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
        original_record = TRANSACTIONS_STORE[tx_id].copy()
        TRANSACTIONS_STORE[tx_id].update(updates)
        TRANSACTIONS_STORE[tx_id]["id"] = tx_id
        if not self._save_transactions():
            TRANSACTIONS_STORE[tx_id] = original_record
            self._send_json(500, {"error": "Transaction update could not be persisted"})
            return
        self._send_json(200, TRANSACTIONS_STORE[tx_id])

    def do_DELETE(self):
        if not self._authenticate():
            return
        tx_id = self._parse_id()
        if tx_id is None or tx_id not in TRANSACTIONS_STORE:
            self._send_json(404, {"error": "Transaction not found"})
            return
        deleted = TRANSACTIONS_STORE.pop(tx_id)
        if not self._save_transactions():
            TRANSACTIONS_STORE[tx_id] = deleted
            self._send_json(500, {"error": "Transaction could not be deleted persistently"})
            return
        self._send_json(200, {"deleted": deleted})


if __name__ == "__main__":
    port = int(os.getenv("API_PORT", "8000"))
    server = HTTPServer(("0.0.0.0", port), MoMoAPIHandler)
    print(f"MoMo SMS REST API running on http://localhost:{port}")
    server.serve_forever()

