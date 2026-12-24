
import hashlib
from pathlib import Path
from collections import defaultdict, Counter
import json

FOLDER = Path("data/documents/gnotheia")

groups = defaultdict(list)

for file in FOLDER.glob("*.txt"):

    content = file.read_text(
        encoding="utf-8",
        errors="replace"
    ).strip()

    if not content:
        continue

    digest = hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()

    groups[digest].append(file)

duplicate_groups = {
    digest: files
    for digest, files in groups.items()
    if len(files) > 1
}

type_duplicates = Counter()
type_unique = Counter()

for files in groups.values():

    for file in files:
        meta_file = file.with_suffix(".meta.json")

        if meta_file.exists():
            metadata = json.loads(
                meta_file.read_text(encoding="utf-8")
            )

            doc_type = metadata.get("doc_type", "unknown")
            type_unique[doc_type] += 1

            if len(files) > 1:
                type_duplicates[doc_type] += 1

print("Unique content groups:", len(groups))
print("Duplicate content groups:", len(duplicate_groups))

print("\nDocuments belonging to duplicate groups:")
for key, value in type_duplicates.items():
    print(key, ":", value)

print("\nUnique documents by type:")
for key, value in type_unique.items():
    print(key, ":", value)

print("\nExample duplicate groups:")

for files in list(duplicate_groups.values())[:5]:

    print("\nGroup size:", len(files))

    for file in files[:5]:
        print(" ", file.name)
