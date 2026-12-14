import argparse
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Dict, List, Optional


PATTERNS = [
    ("INCOMING_MONEY", re.compile(r"You have received\s+([\d,]+)\s*RWF\s+from\s+(.+?)\s+\(", re.IGNORECASE)),
    ("PAYMENT_MERCHANT", re.compile(r"TxId:\s*(\d+).*?Your payment of\s+([\d,]+)\s*RWF\s+to\s+(.+?)\s+has been completed", re.IGNORECASE)),
    ("P2P_TRANSFER", re.compile(r"([\d,]+)\s*RWF\s+transferred to\s+(.+?)\s+\((\d+)\)", re.IGNORECASE)),
    ("BANK_DEPOSIT", re.compile(r"bank deposit of\s+([\d,]+)\s*RWF\s+has been added", re.IGNORECASE)),
    ("AIRTIME_BILL", re.compile(r"Your payment of\s+([\d,]+)\s*RWF\s+to\s+(Airtime|MTN Cash Power|Cash Power|.*?)\s+with token", re.IGNORECASE)),
    ("CASH_WITHDRAWAL", re.compile(r"withdrawn\s+([\d,]+)\s*RWF\s+via agent", re.IGNORECASE)),
]


def _clean_num(val: str) -> float:
    return float(val.replace(",", "").strip())


def _extract_tx_id(body: str) -> Optional[str]:
    m = re.search(r"(?:Financial Transaction Id|TxId)\s*:?\s*(\d+)", body, re.IGNORECASE)
    return m.group(1) if m else None


def _extract_balance(body: str) -> Optional[float]:
    m = re.search(r"(?:new balance|NEW BALANCE)\s*:?\s*([\d,]+)\s*RWF", body, re.IGNORECASE)
    return _clean_num(m.group(1)) if m else None


def _extract_fee(body: str) -> float:
    m = re.search(r"Fee was\s*:?\s*([\d,]+)\s*RWF", body, re.IGNORECASE)
    return _clean_num(m.group(1)) if m else 0.0


def parse_sms_node(record_id: int, sms_elem: ET.Element) -> Dict:
    body = sms_elem.attrib.get("body", "")
    raw_date = sms_elem.attrib.get("date", "0")
    readable_date = sms_elem.attrib.get("readable_date", "")

    if raw_date.isdigit() and int(raw_date) > 0:
        timestamp = datetime.fromtimestamp(int(raw_date) / 1000.0, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    else:
        timestamp = readable_date

    tx_type = "OTHER"
    amount = 0.0
    sender = "Unknown"
    receiver = "Unknown"

    for label, pattern in PATTERNS:
        m = pattern.search(body)
        if m:
            tx_type = label
            if label == "INCOMING_MONEY":
                amount = _clean_num(m.group(1))
                sender = m.group(2).strip()
                receiver = "Account Holder"
            elif label == "PAYMENT_MERCHANT":
                amount = _clean_num(m.group(2))
                sender = "Account Holder"
                receiver = m.group(3).strip()
            elif label == "P2P_TRANSFER":
                amount = _clean_num(m.group(1))
                sender = "Account Holder"
                receiver = f"{m.group(2).strip()} ({m.group(3)})"
            elif label == "BANK_DEPOSIT":
                amount = _clean_num(m.group(1))
                sender = "Bank Deposit"
                receiver = "Account Holder"
            elif label == "AIRTIME_BILL":
                amount = _clean_num(m.group(1))
                sender = "Account Holder"
                receiver = m.group(2).strip()
            elif label == "CASH_WITHDRAWAL":
                amount = _clean_num(m.group(1))
                sender = "Account Holder"
                receiver = "MoMo Agent"
            break

    return {
        "id": record_id,
        "external_tx_id": _extract_tx_id(body) or f"SMS-{record_id:05d}",
        "transaction_type": tx_type,
        "amount": amount,
        "fee": _extract_fee(body),
        "balance_after": _extract_balance(body),
        "currency": "RWF",
        "sender": sender,
        "receiver": receiver,
        "timestamp": timestamp,
        "raw_sms": body,
    }


def parse_xml_to_json(xml_path: str) -> List[Dict]:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    return [parse_sms_node(idx, sms) for idx, sms in enumerate(root.findall("sms"), start=1)]


if __name__ == "__main__":
    argp = argparse.ArgumentParser(description="Convert modified_sms_v2.xml into a list of JSON transaction objects.")
    argp.add_argument("--input", default="modified_sms_v2.xml", help="Input XML path")
    argp.add_argument("--output", default="transactions.json", help="Output JSON path")
    args = argp.parse_args()

    records = parse_xml_to_json(args.input)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    print(f"Parsed {len(records)} SMS records into {args.output}")
