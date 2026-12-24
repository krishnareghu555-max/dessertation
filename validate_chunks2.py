
import json
from pathlib import Path

FILE = Path("data/chunks/chunks.jsonl")

short_context = []
short_rules = []

with FILE.open(encoding="utf-8") as f:
    for line in f:
        record = json.loads(line)

        if len(record["text"]) < 150:
            item = {
                "chunk_id": record["chunk_id"],
                "length": len(record["text"]),
                "source": record["source_document"]
            }

            if record["source_type"] == "context_document":
                short_context.append(item)
            else:
                short_rules.append(item)

print("Short context chunks:", len(short_context))
print("Short rule chunks:", len(short_rules))

print("\nSample short context chunks:")
for item in short_context[:10]:
    print(item)
