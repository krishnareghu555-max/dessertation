
import json
from pathlib import Path
from collections import Counter

DOCUMENT_FOLDER = Path("data/documents/gnotheia")

txt_files = list(DOCUMENT_FOLDER.glob("*.txt"))
meta_files = list(DOCUMENT_FOLDER.glob("*.meta.json"))

missing_metadata = []
invalid_metadata = []
doc_types = Counter()
claim_ids = set()

for txt_file in txt_files:
    meta_file = txt_file.with_suffix(".meta.json")

    if not meta_file.exists():
        missing_metadata.append(txt_file.name)
        continue

    try:
        metadata = json.loads(meta_file.read_text(encoding="utf-8"))

        if not metadata.get("claim_id"):
            invalid_metadata.append(txt_file.name)

        doc_types[metadata.get("doc_type", "unknown")] += 1

        if metadata.get("claim_id"):
            claim_ids.add(metadata["claim_id"])

    except Exception:
        invalid_metadata.append(txt_file.name)

print("Total text documents:", len(txt_files))
print("Total metadata files:", len(meta_files))
print("Missing metadata:", len(missing_metadata))
print("Invalid metadata:", len(invalid_metadata))
print("Unique claims:", len(claim_ids))

print("\nDocument types:")
for doc_type, count in doc_types.items():
    print(doc_type, ":", count)

print("\nSample missing files:", missing_metadata[:5])
print("Sample invalid files:", invalid_metadata[:5])
