# MoMo SMS REST API (`momo-sms-rest-api`)

A plain-Python (`http.server`) REST API that parses MTN MobileMoney SMS XML records (`modified_sms_v2.xml`), secures CRUD endpoints with HTTP Basic Authentication, and benchmarks Linear Search ($O(n)$) against Dictionary Lookup ($O(1)$).

## Repository Structure

```text
momo-sms-rest-api/
├── README.md
├── .gitignore
├── api/
│   ├── __init__.py
│   ├── auth.py                  # HTTP Basic Authentication validator
│   └── server.py                # Plain Python http.server REST API (GET, POST, PUT, DELETE)
├── dsa/
│   ├── __init__.py
│   ├── parser.py                # Parses modified_sms_v2.xml into JSON transaction objects
│   └── search_benchmark.py      # Linear Search O(n) vs. Dictionary Lookup O(1) benchmark
├── docs/
│   └── api_docs.md              # Complete endpoint, request/response, and error documentation
├── screenshots/
│   └── .gitkeep                 # Place curl / Postman test screenshots here
└── MoMo_SMS_REST_API_Report.pdf # Final PDF Report (Security, Endpoints, DSA & Reflection)
```

## Setup & Usage (No External Dependencies Required)

Uses only Python 3.8+ standard library modules (`http.server`, `xml.etree.ElementTree`, `json`, `base64`, `hmac`, `re`, `time`).

1. **Place `modified_sms_v2.xml` in the project root directory.**
2. **Parse the XML file into JSON (`transactions.json`):**
   ```bash
   python3 -m dsa.parser --input modified_sms_v2.xml --output transactions.json
   ```
3. **Run the DSA Search Efficiency Benchmark (Linear Search vs. Dictionary Lookup):**
   ```bash
   python3 -m dsa.search_benchmark --input transactions.json
   ```
4. **Start the REST API Server:**
   ```bash
   export API_USER="admin"
   export API_PASS="secret123"
   python3 -m api.server
   ```
   The server listens on `http://localhost:8000` and automatically loads `transactions.json` (or parses `modified_sms_v2.xml` if present).

## Quick `curl` Test Commands

- **Successful `GET /transactions` (200 OK):**
  ```bash
  curl -i -u admin:secret123 http://localhost:8000/transactions
  ```
- **Unauthorized `GET /transactions` (401 Unauthorized):**
  ```bash
  curl -i -u admin:wrongpass http://localhost:8000/transactions
  ```
- **Create `POST /transactions` (201 Created):**
  ```bash
  curl -i -u admin:secret123 -X POST http://localhost:8000/transactions \
    -H "Content-Type: application/json" \
    -d '{"transaction_type":"INCOMING_MONEY","amount":5000,"sender":"Alice","receiver":"Self","timestamp":"2024-07-15T10:00:00Z"}'
  ```
- **Update `PUT /transactions/1` (200 OK):**
  ```bash
  curl -i -u admin:secret123 -X PUT http://localhost:8000/transactions/1 \
    -H "Content-Type: application/json" \
    -d '{"amount":2500}'
  ```
- **Delete `DELETE /transactions/1` (200 OK):**
  ```bash
  curl -i -u admin:secret123 -X DELETE http://localhost:8000/transactions/1
  ```
