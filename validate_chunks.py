
import json
from pathlib import Path
from collections import Counter

FILE = Path("data/chunks/chunks.jsonl")

counts = Counter()
lengths = []
chunk_ids = set()
missing_metadata = 0
short_chunks = []

with FILE.open(encoding="utf-8") as f:
    for line in f:
        record = json.loads(line)

        counts[record["source_type"]] += 1
        lengths.append(len(record["text"]))

        chunk_ids.add(record["chunk_id"])

        if not record.get("metadata"):
            missing_metadata += 1

        if len(record["text"]) < 150:
            short_chunks.append({
                "chunk_id": record["chunk_id"],
                "length": len(record["text"]),
                "source": record["source_document"]
            })

print("--- Chunk Validation ---")
print("Total chunks:", sum(counts.values()))
print("Context chunks:", counts["context_document"])
print("Rule chunks:", counts["claim_rule"])
print("Unique chunk IDs:", len(chunk_ids))
print("Duplicate chunk IDs:",
      sum(counts.values()) - len(chunk_ids))
print("Missing metadata:", missing_metadata)
print("Chunks below 150 characters:", len(short_chunks))

print("\nSample short chunks:")
for item in short_chunks[:10]:
    print(item)
