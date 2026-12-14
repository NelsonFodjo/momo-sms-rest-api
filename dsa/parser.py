import argparse
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Dict, List, Optional


INPUT_XML_FILE = "modified_sms_v2.xml"
OUTPUT_JSON_FILE = "transactions.json"

CATEGORY_PATTERNS = [
    ("INCOMING_MONEY", re.compile(r"You have received\s+([\d,]+)\s*RWF\s+from\s+(.+?)\s+\(", re.IGNORECASE)),
    ("PAYMENT_MERCHANT", re.compile(r"TxId:\s*(\d+).*?Your payment of\s+([\d,]+)\s*RWF\s+to\s+(.+?)\s+has been completed", re.IGNORECASE)),
    ("P2P_TRANSFER", re.compile(r"([\d,]+)\s*RWF\s+transferred to\s+(.+?)\s+\((\d+)\)", re.IGNORECASE)),
    ("BANK_DEPOSIT", re.compile(r"bank deposit of\s+([\d,]+)\s*RWF\s+has been added", re.IGNORECASE)),
    ("AIRTIME_BILL", re.compile(r"Your payment of\s+([\d,]+)\s*RWF\s+to\s+(Airtime|MTN Cash Power|Cash Power|.*?)\s+with token", re.IGNORECASE)),
    ("CASH_WITHDRAWAL", re.compile(r"withdrawn\s+([\d,]+)\s*RWF\s+via agent", re.IGNORECASE)),
]


def clean_amount(raw: str) -> float:
    return float(raw.replace(",", "").strip())


def extract_balance(body: str) -> Optional[float]:
    m = re.search(r"(?:new balance|NEW BALANCE)\s*:?\s*([\d,]+)\s*RWF", body, re.IGNORECASE)
    return clean_amount(m.group(1)) if m else None


def extract_fee(body: str) -> float:
    m = re.search(r"Fee was\s*:?\s*([\d,]+)\s*RWF", body, re.IGNORECASE)
    return clean_amount(m.group(1)) if m else 0.0


def extract_tx_id(body: str) -> Optional[str]:
    m = re.search(r"(?:Financial Transaction Id|TxId)\s*:?\s*(\d+)", body, re.IGNORECASE)
    return m.group(1) if m else None


def parse_sms_element(idx: int, sms_elem: ET.Element) -> Dict:
    body = sms_elem.attrib.get("body", "")
    date_ms = int(sms_elem.attrib.get("date", "0"))
    readable_date = sms_elem.attrib.get("readable_date", "")
    iso_timestamp = datetime.fromtimestamp(date_ms / 1000.0, timezone.utc).isoformat().replace("+00:00", "Z") if date_ms else readable_date

    category = "OTHER"
    amount = 0.0
    counterparty = None

    for cat_code, pattern in CATEGORY_PATTERNS:
        match = pattern.search(body)
        if match:
            category = cat_code
            if cat_code == "INCOMING_MONEY":
                amount = clean_amount(match.group(1))
                counterparty = match.group(2).strip()
            elif cat_code == "PAYMENT_MERCHANT":
                amount = clean_amount(match.group(2))
                counterparty = match.group(3).strip()
            elif cat_code == "P2P_TRANSFER":
                amount = clean_amount(match.group(1))
                counterparty = f"{match.group(2).strip()} ({match.group(3)})"
            elif cat_code in ("BANK_DEPOSIT", "CASH_WITHDRAWAL"):
                amount = clean_amount(match.group(1))
            elif cat_code == "AIRTIME_BILL":
                amount = clean_amount(match.group(1))
                counterparty = match.group(2).strip()
            break

    return {
        "id": idx,
        "external_tx_id": extract_tx_id(body) or f"SMS-{idx:05d}",
        "category": category,
        "amount": amount,
        "fee": extract_fee(body),
        "balance_after": extract_balance(body),
        "currency": "RWF",
        "counterparty": counterparty,
        "timestamp": iso_timestamp,
        "raw_body": body,
    }


def parse_xml_file(xml_path: str) -> List[Dict]:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    transactions = []
    for idx, sms in enumerate(root.findall("sms"), start=1):
        transactions.append(parse_sms_element(idx, sms))
    return transactions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parse MTN MoMo SMS XML into normalized JSON.")
    parser.add_argument("--input", default=INPUT_XML_FILE, help="Path to modified_sms_v2.xml")
    parser.add_argument("--output", default=OUTPUT_JSON_FILE, help="Output JSON path")
    args = parser.parse_args()

    records = parse_xml_file(args.input)
    with open(args.output, "w", encoding="utf-8") as out_f:
        json.dump(records, out_f, indent=2, ensure_ascii=False)
    print(f"Successfully parsed {len(records)} SMS records into {args.output}.")
