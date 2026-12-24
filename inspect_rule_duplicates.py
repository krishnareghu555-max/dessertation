
import json
import hashlib
from pathlib import Path
from collections import defaultdict

FOLDER = Path("data/documents/gnotheia")

rules = defaultdict(list)

for file in FOLDER.glob("*_rule_*.txt"):
    content = file.read_text(
        encoding="utf-8",
        errors="replace"
    ).strip()

    metadata_file = file.with_suffix(".meta.json")

    if not metadata_file.exists():
        continue

    metadata = json.loads(
        metadata_file.read_text(encoding="utf-8")
    )

    rule_id = metadata.get("rule_id")

    if rule_id:
        rules[rule_id].append({
            "filename": file.name,
            "content_hash": hashlib.sha256(
                content.encode("utf-8")
            ).hexdigest(),
            "claim_id": metadata.get("claim_id"),
            "policy_id": metadata.get("policy_id"),
            "product": metadata.get("product")
        })

print("Total unique rule IDs:", len(rules))

print("\nRule ID consistency check:")

inconsistent_rules = []

for rule_id, records in rules.items():
    hashes = {r["content_hash"] for r in records}

    if len(hashes) > 1:
        inconsistent_rules.append({
            "rule_id": rule_id,
            "occurrences": len(records),
            "versions": len(hashes)
        })

print("\n--- Complete Rule Consistency Check ---")
print("Total rule IDs:", len(rules))
print("Rule IDs with multiple text versions:",
      len(inconsistent_rules))

for item in inconsistent_rules[:20]:
    print(item)

# for rule_id, records in list(rules.items())[:10]:
#     hashes = {r["content_hash"] for r in records}
#     claims = {r["claim_id"] for r in records}

#     print(f"\nRule ID: {rule_id}")
#     print("Occurrences:", len(records))
#     print("Distinct text versions:", len(hashes))
#     print("Associated claims:", len(claims))
#     print("Sample:", records[0])
