
import json
from pathlib import Path
from collections import Counter

FOLDER = Path("data/processed/context_documents")

lengths = []
type_lengths = {}

for file in FOLDER.glob("*.txt"):
    text = file.read_text(
        encoding="utf-8",
        errors="replace"
    ).strip()

    metadata_file = file.with_suffix(".meta.json")

    if metadata_file.exists():
        metadata = json.loads(
            metadata_file.read_text(encoding="utf-8")
        )
        doc_type = metadata.get(
            "document_type", "unknown"
        )
    else:
        doc_type = "unknown"

    lengths.append(len(text))
    type_lengths.setdefault(doc_type, []).append(len(text))

print("Total documents:", len(lengths))
print("Minimum length:", min(lengths))
print("Maximum length:", max(lengths))
print("Average length:", round(sum(lengths) / len(lengths)))

lengths_sorted = sorted(lengths)

for percentile in [50, 75, 90, 95, 99]:
    index = int((percentile / 100) * (len(lengths_sorted) - 1))
    print(f"P{percentile}:", lengths_sorted[index])

print("\n--- Length by document type ---")

for doc_type, values in sorted(type_lengths.items()):
    print(
        doc_type,
        "| Count:", len(values),
        "| Average:", round(sum(values) / len(values)),
        "| Maximum:", max(values)
    )
