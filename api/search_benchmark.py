import argparse
import json
import os
import time
from typing import Dict, List, Optional


def linear_search(transactions: List[Dict], target_id: int) -> Optional[Dict]:
    """O(n): Sequentially scans through the list of transaction dictionaries."""
    for tx in transactions:
        if tx.get("id") == target_id:
            return tx
    return None


def build_transaction_dict(transactions: List[Dict]) -> Dict[int, Dict]:
    """Builds a hash table mapping integer id -> transaction dict."""
    return {tx["id"]: tx for tx in transactions}


def dictionary_lookup(tx_map: Dict[int, Dict], target_id: int) -> Optional[Dict]:
    """O(1) average: Direct key lookup in a Python dictionary (hash table)."""
    return tx_map.get(target_id)


def load_or_generate_records(json_path: str, min_records: int = 50) -> List[Dict]:
    if os.path.exists(json_path):
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if len(data) >= 20:
                return data
    return [
        {
            "id": i,
            "external_tx_id": f"7666202{i:04d}",
            "transaction_type": "INCOMING_MONEY" if i % 2 == 0 else "PAYMENT_MERCHANT",
            "amount": float(1000 * i),
            "sender": f"User_{i}",
            "receiver": "Account Holder",
            "timestamp": f"2024-06-{(i % 28) + 1:02d}T12:00:00Z",
        }
        for i in range(1, min_records + 1)
    ]


def benchmark(records: List[Dict], iterations: int = 20000) -> Dict:
    tx_dict = build_transaction_dict(records)
    n = len(records)
    probe_ids = [1, max(1, n // 4), max(1, n // 2), max(1, (3 * n) // 4), n]

    start_lin = time.perf_counter()
    for _ in range(iterations):
        for pid in probe_ids:
            linear_search(records, pid)
    linear_ms = (time.perf_counter() - start_lin) * 1000.0

    start_dict = time.perf_counter()
    for _ in range(iterations):
        for pid in probe_ids:
            dictionary_lookup(tx_dict, pid)
    dict_ms = (time.perf_counter() - start_dict) * 1000.0

    speedup = linear_ms / dict_ms if dict_ms > 0 else float("inf")
    return {
        "record_count": n,
        "total_lookups": iterations * len(probe_ids),
        "linear_search_ms": round(linear_ms, 4),
        "dictionary_lookup_ms": round(dict_ms, 4),
        "speedup_factor": round(speedup, 2),
    }


if __name__ == "__main__":
    argp = argparse.ArgumentParser(description="Compare Linear Search vs Dictionary Lookup efficiency.")
    argp.add_argument("--input", default="transactions.json", help="Optional JSON file from dsa/parser.py")
    argp.add_argument("--iterations", type=int, default=20000, help="Number of benchmark loops")
    args = argp.parse_args()

    dataset = load_or_generate_records(args.input)
    results = benchmark(dataset, iterations=args.iterations)
    print(json.dumps(results, indent=2))
