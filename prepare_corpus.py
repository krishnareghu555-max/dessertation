
import json
from pathlib import Path
from collections import defaultdict

SOURCE = Path("data/documents/gnotheia")
OUTPUT = Path("data/processed")

CONTEXT_OUTPUT = OUTPUT / "context_documents"
RULE_OUTPUT = OUTPUT / "unique_rules"

CONTEXT_OUTPUT.mkdir(parents=True, exist_ok=True)
RULE_OUTPUT.mkdir(parents=True, exist_ok=True)

rules = defaultdict(list)

context_count = 0
missing_metadata = 0

for txt_file in SOURCE.glob("*.txt"):
    meta_file = txt_file.with_suffix(".meta.json")

    if not meta_file.exists():
        missing_metadata += 1
        continue

    text = txt_file.read_text(
        encoding="utf-8",
        errors="replace"
    ).strip()

    metadata = json.loads(
        meta_file.read_text(encoding="utf-8")
    )

    doc_type = metadata.get("doc_type")

    if doc_type == "context_document":
        output_file = CONTEXT_OUTPUT / txt_file.name

        output_file.write_text(text, encoding="utf-8")

        output_meta = output_file.with_suffix(".meta.json")
        output_meta.write_text(
            json.dumps(metadata, indent=2),
            encoding="utf-8"
        )

        context_count += 1

    elif doc_type == "claim_rule":
        rule_id = metadata.get("rule_id")

        if not rule_id:
            print("Missing rule ID:", txt_file.name)
            continue

        rules[rule_id].append({
            "text": text,
            "metadata": metadata,
            "filename": txt_file.name
        })

# Write one record per unique rule ID.
for rule_id, records in rules.items():

    unique_texts = {record["text"] for record in records}

    if len(unique_texts) != 1:
        raise ValueError(
            f"Inconsistent text found for rule {rule_id}"
        )

    rule_text = records[0]["text"]

    associations = [
        record["metadata"]
        for record in records
    ]

    output_record = {
        "rule_id": rule_id,
        "text": rule_text,
        "associations": associations
    }

    output_file = RULE_OUTPUT / f"{rule_id}.json"

    output_file.write_text(
        json.dumps(output_record, indent=2),
        encoding="utf-8"
    )

print("\n--- Processed Corpus Statistics ---")
print("Context documents:", context_count)
print("Unique rules:", len(rules))
print("Rule associations:", sum(map(len, rules.values())))
print("Missing metadata:", missing_metadata)
print("Output directory:", OUTPUT)
