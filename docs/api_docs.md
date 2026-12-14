# MoMo SMS REST API Documentation

## Base URL

`http://localhost:8000`

Set `API_PORT` to use another port, for example:

```bash
API_PORT=8080 python3 api/server.py
```

## Authentication

Every endpoint requires HTTP Basic Authentication.

- Username: `API_USER`, default `admin`
- Password: `API_PASS`, default `secret123`

```bash
export API_USER="admin"
export API_PASS="secret123"
python3 api/server.py
```

Example Authorization header:

```text
Authorization: Basic YWRtaW46c2VjcmV0MTIz
```

Missing or invalid credentials return `401 Unauthorized`.

## Transaction Schema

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

## GET /transactions

Returns all transactions.

```bash
curl -i -u admin:secret123 http://localhost:8000/transactions
```

Successful response:

```json
{
  "count": 1691,
  "data": []
}
```

`data` contains transaction objects.

## GET /transactions/{id}

Returns one transaction by its numeric ID.

```bash
curl -i -u admin:secret123 http://localhost:8000/transactions/2
```

Successful response: `200 OK` and a transaction object.

Unknown ID:

```json
{"error": "Transaction 999 not found"}
```

## POST /transactions

Creates and persists a transaction.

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

The server assigns the next numeric `id`. Successful response: `201 Created`.
Malformed JSON: `400 Bad Request`.

## PUT /transactions/{id}

Updates and persists existing fields.

```bash
curl -i -u admin:secret123 \
  -X PUT http://localhost:8000/transactions/1 \
  -H "Content-Type: application/json" \
  -d '{"amount": 2500.0, "fee": 50.0}'
```

Successful response: `200 OK` and the updated transaction.
Unknown ID: `404 Not Found`. Malformed JSON: `400 Bad Request`.

## DELETE /transactions/{id}

Deletes and persists removal of a transaction.

```bash
curl -i -u admin:secret123 \
  -X DELETE http://localhost:8000/transactions/1
```

Successful response:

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

Unknown ID: `404 Not Found`.

## Error Codes

| Status | Cause |
|---|---|
| `200 OK` | Successful GET, PUT, or DELETE |
| `201 Created` | Transaction created |
| `400 Bad Request` | Malformed JSON |
| `401 Unauthorized` | Missing or invalid Basic Authentication |
| `404 Not Found` | Unknown transaction or endpoint |
| `500 Internal Server Error` | `transactions.json` could not be written |
