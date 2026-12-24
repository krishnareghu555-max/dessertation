
import json
import re
from pathlib import Path
from collections import Counter

CONTEXT_DIR = Path("data/processed/context_documents")
RULE_DIR = Path("data/processed/unique_rules")
OUTPUT_DIR = Path("data/chunks")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHUNK_SIZE = 900
CHUNK_OVERLAP = 150
MIN_BOUNDARY = int(CHUNK_SIZE * 0.70)


def split_text(text):
    """Split long text, preferring natural text boundaries."""

    text = text.strip()

    if len(text) <= CHUNK_SIZE:
        return [text] if text else []

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))

        if end < len(text):
            # Prefer a paragraph or sentence boundary.
            candidates = [
                text.rfind("\n", start + MIN_BOUNDARY, end),
                text.rfind(". ", start + MIN_BOUNDARY, end),
                text.rfind("? ", start + MIN_BOUNDARY, end),
                text.rfind("! ", start + MIN_BOUNDARY, end),
                text.rfind(" ", start + MIN_BOUNDARY, end)
            ]

            boundary = max(candidates)

            if boundary > start:
                end = boundary + 1

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        next_start = max(start + 1, end - CHUNK_OVERLAP)

        # Avoid starting in the middle of a word.
        while next_start < len(text) and text[next_start].isspace():
            next_start += 1

        start = next_start

    return chunks


all_chunks = []
chunk_counts = Counter()
source_document_count = 0

# 1. Process context documents.
for txt_file in CONTEXT_DIR.glob("*.txt"):

    metadata_file = txt_file.with_suffix(".meta.json")

    if not metadata_file.exists():
        print("Missing metadata:", txt_file.name)
        continue

    text = txt_file.read_text(
        encoding="utf-8",
        errors="replace"
    ).strip()

    metadata = json.loads(
        metadata_file.read_text(encoding="utf-8")
    )

    document_chunks = split_text(text)

    for index, chunk in enumerate(document_chunks):

        record = {
            "chunk_id": f"{txt_file.stem}_chunk_{index + 1}",
            "text": chunk,
            "source_document": txt_file.name,
            "chunk_index": index,
            "total_chunks": len(document_chunks),
            "source_type": "context_document",
            "metadata": metadata
        }

        all_chunks.append(record)

    source_document_count += 1
    chunk_counts["context_document"] += len(document_chunks)


# 2. Process unique claim rules.
for rule_file in RULE_DIR.glob("*.json"):

    rule = json.loads(
        rule_file.read_text(encoding="utf-8")
    )

    record = {
        "chunk_id": f"rule_{rule['rule_id']}",
        "text": rule["text"],
        "source_document": rule_file.name,
        "chunk_index": 0,
        "total_chunks": 1,
        "source_type": "claim_rule",
        "metadata": {
            "rule_id": rule["rule_id"],
            "associations": rule["associations"]
        }
    }

    all_chunks.append(record)
    chunk_counts["claim_rule"] += 1


# 3. Save chunks in JSONL format.
output_file = OUTPUT_DIR / "chunks.jsonl"

with output_file.open("w", encoding="utf-8") as f:
    for record in all_chunks:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


# 4. Report statistics.
print("\n--- Chunking Statistics ---")
print("Context documents processed:", source_document_count)
print("Context chunks:", chunk_counts["context_document"])
print("Unique rule chunks:", chunk_counts["claim_rule"])
print("Total chunks:", len(all_chunks))
print("Output:", output_file)

lengths = [len(record["text"]) for record in all_chunks]

if lengths:
    print("Minimum chunk length:", min(lengths))
    print("Maximum chunk length:", max(lengths))
    print("Average chunk length:", round(sum(lengths) / len(lengths)))
