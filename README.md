# MoMo SMS REST API

A plain-Python REST API for MTN MoMo SMS data. The project parses
`modified_sms_v2.xml`, normalizes transactions into `transactions.json`,
provides authenticated CRUD endpoints, and compares linear search with
dictionary lookup.

No third-party Python packages are required. Python 3.8 or newer is sufficient.

## Project Structure

```text
momo-sms-rest-api/
├── README.md
├── .gitignore
├── modified_sms_v2.xml
├── transactions.json
├── api/
│   ├── auth.py
│   └── server.py
├── dsa/
│   ├── parser.py
│   └── search_benchmark.py
└── docs/
    └── api_docs.md
```

## Prerequisites

- Python 3.8+
- `modified_sms_v2.xml` in the project root
- A terminal opened at the project root

## Parse the SMS XML

Run the parser without any arguments:

```bash
python3 dsa/parser.py
```

The default input is `modified_sms_v2.xml`, and the default output is
`transactions.json`. The XML must contain `<sms>` elements with `body`,
`date`, and `readable_date` attributes.

Optional arguments remain available:

```bash
python3 dsa/parser.py --input path/to/file.xml --output path/to/output.json
```

The parser creates one object per `<sms>` element:

```json
{
  "id": 1,
  "external_tx_id": "76662021700",
  "category": "INCOMING_MONEY",
  "amount": 2000.0,
  "fee": 0.0,
  "balance_after": 2000.0,
  "currency": "RWF",
  "counterparty": "Jane Smith",
  "timestamp": "2024-05-10T14:30:58.724000Z",
  "raw_body": "Original SMS text"
}
```

Supported category values are:

- `INCOMING_MONEY`
- `PAYMENT_MERCHANT`
- `P2P_TRANSFER`
- `BANK_DEPOSIT`
- `AIRTIME_BILL`
- `CASH_WITHDRAWAL`
- `OTHER`

For SMS messages that do not match a category pattern, the parser keeps
`OTHER`, `amount: 0.0`, and `counterparty: null`. If no transaction ID is found,
`external_tx_id` uses `SMS-00001`, `SMS-00002`, and so on.

## Run the Search Benchmark

Run the benchmark with no arguments:

```bash
python3 dsa/search_benchmark.py
```

The benchmark uses 1,693 synthetic records, looks up five target IDs, and
repeats all lookups 10,000 times. It prints the linear search time, dictionary
lookup time, and speedup factor.

## Start the REST API

Set credentials and start the server:

```bash
export API_USER="admin"
export API_PASS="secret123"
python3 api/server.py
```

The server listens on `0.0.0.0:8000`. Its public URL is
`http://localhost:8000`.

To use a custom port:

```bash
API_PORT=8080 python3 api/server.py
```

The API credentials default to `admin` / `secret123` when `API_USER` and
`API_PASS` are not set.

### Authentication

Every endpoint requires HTTP Basic Authentication.

Example:

```bash
curl -u admin:secret123 http://localhost:8000/transactions
```

Missing or invalid credentials return `401 Unauthorized`.

## API Endpoints

### List transactions

```http
GET /transactions
```

Returns the in-memory transaction store:

```json
{
  "count": 1,
  "data": [
    {
      "id": 1,
      "external_tx_id": "76662021700",
      "category": "INCOMING_MONEY",
      "amount": 2000.0,
      "fee": 0.0,
      "balance_after": 2000.0,
      "currency": "RWF",
      "counterparty": "Jane Smith",
      "timestamp": "2024-05-10T16:30:51Z"
    }
  ]
}
```

Example:

```bash
curl -i -u admin:secret123 http://localhost:8000/transactions
```

### Get one transaction

```http
GET /transactions/{id}
```

Example:

```bash
curl -i -u admin:secret123 http://localhost:8000/transactions/1
```

A missing numeric ID returns `404`:

```json
{"error": "Transaction 999 not found"}
```

### Create a transaction

```http
POST /transactions
Content-Type: application/json
```

Example:

```bash
curl -i -u admin:secret123 \
  -X POST http://localhost:8000/transactions \
  -H "Content-Type: application/json" \
  -d '{
    "external_tx_id": "SMS-00001",
    "category": "INCOMING_MONEY",
    "amount": 5000.0,
    "fee": 0.0,
    "balance_after": 5000.0,
    "currency": "RWF",
    "counterparty": "Alice",
    "timestamp": "2024-07-15T10:00:00Z",
    "raw_body": "You have received 5,000 RWF from Alice"
  }'
```

The server assigns the next numeric `id` and returns `201 Created`. The
current implementation does not require or validate a fixed set of fields,
although malformed JSON returns `400`.

### Update a transaction

```http
PUT /transactions/{id}
Content-Type: application/json
```

Example:

```bash
curl -i -u admin:secret123 \
  -X PUT http://localhost:8000/transactions/1 \
  -H "Content-Type: application/json" \
  -d '{"amount": 2500.0, "fee": 50.0}'
```

The update merges fields into the existing record, forces `id` to remain the
route ID, and returns `200 OK`. An unknown ID returns `404`.

### Delete a transaction

```http
DELETE /transactions/{id}
```

Example:

```bash
curl -i -u admin:secret123 \
  -X DELETE http://localhost:8000/transactions/1
```

The server returns `200 OK` and the deleted object:

```json
{
  "deleted": {
    "id": 1,
    "external_tx_id": "76662021700",
    "category": "INCOMING_MONEY",
    "amount": 2000.0
  }
}
```

An unknown ID returns `404`.

## Response and Error Codes

| Status | Meaning |
|---|---|
| `200 OK` | Successful GET, PUT, or DELETE |
| `201 Created` | Transaction created successfully |
| `400 Bad Request` | Request body contains malformed JSON |
| `401 Unauthorized` | Missing or invalid Basic Authentication credentials |
| `404 Not Found` | Unknown transaction or endpoint |

## Data Lifetime

The API loads `transactions.json` into an in-memory Python dictionary when the
server starts. Run `python3 dsa/parser.py` first if the JSON file is missing.

Changes made through POST, PUT, and DELETE are saved back to
`transactions.json`. Restarting the server reloads the persisted file.

## Submission Deliverables Checklist

Present in this repository:

- [x] `api/` server and Basic Authentication implementation
- [x] `dsa/parser.py` XML-to-JSON parser
- [x] `dsa/search_benchmark.py` linear-search and dictionary-lookup benchmark
- [x] `docs/api_docs.md` endpoint documentation
- [x] `README.md` setup and usage instructions
- [x] `transactions.json` generated from the XML dataset

Still required outside the code implementation:

- [ ] Team participation sheet containing the team name, assignment title,
  member roles, participation, meetings, and notes
- [ ] PDF report covering API security, endpoint documentation, DSA results,
  and Basic Authentication limitations

Screenshot evidence is available in `screenshots/`:

- `01_authenticated_get.png`
- `02_unauthorized_get.png`
- `03_post.png`
- `04_put.png`
- `05_delete.png`
- `06_benchmark.png`
- `07_parser.png`
