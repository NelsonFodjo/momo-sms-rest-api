import time
from typing import Dict, List, Optional


def linear_search(records: List[Dict], target_id: int) -> Optional[Dict]:
    """O(n) sequential scan across list of transaction dictionaries."""
    for record in records:
        if record.get("id") == target_id:
            return record
    return None


def build_lookup_index(records: List[Dict]) -> Dict[int, Dict]:
    """Builds a hash map keyed by transaction ID for O(1) average lookup."""
    return {record["id"]: record for record in records}


def dict_lookup(index: Dict[int, Dict], target_id: int) -> Optional[Dict]:
    """O(1) average-case dictionary lookup."""
    return index.get(target_id)


def run_benchmark(sample_size: int = 1693, iterations: int = 10000) -> None:
    records = [
        {"id": i, "external_tx_id": f"TX-{100000 + i}", "amount": 1500.0 + i, "category": "INCOMING_MONEY"}
        for i in range(1, sample_size + 1)
    ]
    index = build_lookup_index(records)
    target_ids = [1, sample_size // 4, sample_size // 2, (3 * sample_size) // 4, sample_size]

    t0 = time.perf_counter()
    for _ in range(iterations):
        for tid in target_ids:
            linear_search(records, tid)
    linear_elapsed = (time.perf_counter() - t0) * 1000

    t1 = time.perf_counter()
    for _ in range(iterations):
        for tid in target_ids:
            dict_lookup(index, tid)
    dict_elapsed = (time.perf_counter() - t1) * 1000

    speedup = linear_elapsed / dict_elapsed if dict_elapsed > 0 else float("inf")
    print(f"Dataset size: {sample_size} records | Lookups: {iterations * len(target_ids)}")
    print(f"Linear Search O(n):      {linear_elapsed:.3f} ms")
    print(f"Dictionary Lookup O(1):  {dict_elapsed:.3f} ms")
    print(f"Speedup Factor:          {speedup:.1f}x faster")


if __name__ == "__main__":
    run_benchmark()
