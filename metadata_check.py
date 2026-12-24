
from pathlib import Path
import json

folder = Path("data/documents/gnotheia")

text_files = list(folder.glob("*.txt"))
metadata_files = list(folder.glob("*.meta.json"))

print("Text documents:", len(text_files))
print("Metadata files:", len(metadata_files))

# Inspect one document
if text_files:
    file = text_files[0]

    print("\nDocument:", file.name)
    print(file.read_text(encoding="utf-8")[:500])

    metadata_file = folder / f"{file.stem}.meta.json"

    if metadata_file.exists():
        print("\nMetadata:")
        print(json.dumps(
            json.loads(metadata_file.read_text()),
            indent=2
        ))
    else:
        print("\nMetadata file not found!")