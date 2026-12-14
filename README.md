# MoMo SMS Analytics & ETL Pipeline (`momo-sms-analytics`)

End-to-end ETL, relational database schema, REST API, and data structures & algorithms (DSA) benchmarking suite for processing MTN MobileMoney SMS XML transaction records (`modified_sms_v2.xml`).

## Repository Structure

```text
momo-sms-analytics/
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── database/
│   └── database_setup.sql       # MySQL 8.0+ DDL, constraints, indexes, and seed data
├── dsa/
│   ├── __init__.py
│   ├── parser.py                # XML parsing, regex extraction, and normalization
│   └── search_benchmark.py      # Linear Search vs. Dictionary Lookup O(1) benchmark
├── api/
│   ├── __init__.py
│   ├── server.py                # REST API server (CRUD + Basic Auth)
│   └── auth.py                  # HTTP Basic Authentication helpers
├── examples/
│   └── transaction_schema.json  # Normalized JSON schema & sample payload
└── docs/
    └── architecture.md          # System architecture & ERD overview
```

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Initialize the MySQL database:**
   ```bash
   mysql -u root -p < database/database_setup.sql
   ```
3. **Parse XML & run DSA benchmark:**
   ```bash
   python -m dsa.parser --input modified_sms_v2.xml --output examples/parsed_transactions.json
   python -m dsa.search_benchmark
   ```
4. **Start the REST API server:**
   ```bash
   python -m api.server
   ```
