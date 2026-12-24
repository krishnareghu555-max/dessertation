
import json
import hashlib
from pathlib import Path
from collections import Counter

DOCUMENT_FOLDER = Path("data/documents/gnotheia")

txt_files = list(DOCUMENT_FOLDER.glob("*.txt"))

empty_files = []
duplicate_content = {}
content_hashes = set()
total_chars = 0
short_files = 0
type_counts = Counter()

for file in txt_files:

    text = file.read_text(
        encoding="utf-8",
        errors="replace"
    ).strip()

    if not text:
        empty_files.append(file.name)
        continue

    total_chars += len(text)

    if len(text) < 100:
        short_files += 1

    content_hash = hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()

    if content_hash in content_hashes:
        duplicate_content[file.name] = content_hash
    else:
        content_hashes.add(content_hash)

    meta_file = file.with_suffix(".meta.json")

    if meta_file.exists():
        metadata = json.loads(
            meta_file.read_text(encoding="utf-8")
        )
        type_counts[metadata.get("doc_type", "unknown")] += 1

print("Total documents:", len(txt_files))
print("Empty documents:", len(empty_files))
print("Documents under 100 characters:", short_files)
print("Duplicate content files:", len(duplicate_content))
print("Total text characters:", total_chars)

print("\nDocument types:")
for key, value in type_counts.items():
    print(key, ":", value)

print("\nAverage characters per non-empty document:",
      round(total_chars / max(1, len(txt_files) - len(empty_files)), 2))

print("\nSample empty files:", empty_files[:5])
print("Sample duplicate files:", list(duplicate_content)[:5])
