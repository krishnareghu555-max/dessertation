
import json
import os
import time
from pathlib import Path
import re
import faiss
import numpy as np
from google import genai
from google.genai import types


# ---------------- CONFIGURATION ----------------

CHUNKS_FILE = Path("data/chunks/chunks.jsonl")
OUTPUT_DIR = Path("data/faiss")

MODEL = "gemini-embedding-001"
DIMENSIONS = 768
BATCH_SIZE = 16

# None means process the complete corpus.
MAX_RECORDS_PER_TYPE = None

MAX_RETRIES = 5

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is not configured.")

if not CHUNKS_FILE.exists():
    raise FileNotFoundError(CHUNKS_FILE)

client = genai.Client(api_key=api_key)


# ---------------- LOAD CHUNKS ----------------

collections = {
    "context": [],
    "rules": []
}

with CHUNKS_FILE.open(encoding="utf-8") as f:
    for line in f:
        if not line.strip():
            continue

        record = json.loads(line)

        if record["source_type"] == "context_document":
            collections["context"].append(record)

        elif record["source_type"] == "claim_rule":
            collections["rules"].append(record)


# ---------------- EMBEDDING FUNCTION ----------------


def generate_embeddings(texts):

    for attempt in range(MAX_RETRIES):
        try:
            response = client.models.embed_content(
                model=MODEL,
                contents=texts,
                config=types.EmbedContentConfig(
                    task_type="RETRIEVAL_DOCUMENT",
                    output_dimensionality=DIMENSIONS
                )
            )

            vectors = np.asarray(
                [item.values for item in response.embeddings],
                dtype=np.float32
            )

            if vectors.shape != (len(texts), DIMENSIONS):
                raise ValueError(
                    f"Unexpected embedding shape: {vectors.shape}"
                )

            if not np.isfinite(vectors).all():
                raise ValueError("Invalid values in embeddings.")

            faiss.normalize_L2(vectors)

            # Stay comfortably below the free-tier request limit.
            time.sleep(2)

            return vectors

        except Exception as exc:

            if attempt == MAX_RETRIES - 1:
                print("Maximum retries reached. Stopping safely.")
                raise

            error_message = str(exc).lower()

            # Handle Google API quota/rate-limit errors.
            if "429" in error_message or "resource_exhausted" in error_message:

                # Extract Google's suggested retry delay, if available.
                match = re.search(
                    r"retrydelay['\"]?\s*:\s*['\"]?(\d+)s",
                    str(exc),
                    re.IGNORECASE
                )

                suggested_wait = int(match.group(1)) if match else 30

                wait = max(30, suggested_wait + 5) * (2 ** attempt)

                # Avoid excessively long automatic waits.
                wait = min(wait, 300)

                print(
                    f"Google quota limit reached. "
                    f"Waiting {wait} seconds before retry..."
                )

            else:
                wait = min(5 * (2 ** attempt), 120)

                print(
                    f"Temporary embedding error: {exc}. "
                    f"Retrying in {wait} seconds..."
                )

            time.sleep(wait)

# ---------------- CACHE VALIDATION ----------------

def valid_cached_batch(vector_file, record_file, expected_records):
    if not vector_file.exists() or not record_file.exists():
        return False

    try:
        vectors = np.load(vector_file)

        with record_file.open(encoding="utf-8") as f:
            cached_records = [json.loads(line) for line in f if line.strip()]

        if vectors.shape != (len(expected_records), DIMENSIONS):
            return False

        if not np.isfinite(vectors).all():
            return False

        if not np.allclose(
            np.linalg.norm(vectors, axis=1),
            1.0,
            atol=1e-3
        ):
            return False

        if cached_records != expected_records:
            return False

        return True

    except Exception:
        return False


# ---------------- PROCESS COLLECTION ----------------

def process_collection(name, records):
    output = OUTPUT_DIR / name
    output.mkdir(parents=True, exist_ok=True)

    if MAX_RECORDS_PER_TYPE is not None:
        records = records[:MAX_RECORDS_PER_TYPE]

    total = len(records)
    total_batches = (total + BATCH_SIZE - 1) // BATCH_SIZE

    print(f"\n{'=' * 55}")
    print(f"Processing {name}: {total:,} records")
    print(f"Total batches: {total_batches:,}")
    print(f"{'=' * 55}")

    # Generate or reuse each batch.
    for batch_number, start in enumerate(
        range(0, total, BATCH_SIZE)
    ):
        batch = records[start:start + BATCH_SIZE]

        vector_file = output / f"batch_{batch_number:05d}.npy"
        record_file = output / f"batch_{batch_number:05d}.jsonl"

        if valid_cached_batch(
            vector_file, record_file, batch
        ):
            print(
                f"[{batch_number + 1}/{total_batches}] "
                "Valid cache. Skipping."
            )
            continue

        print(
            f"[{batch_number + 1}/{total_batches}] "
            f"Embedding {len(batch)} records..."
        )

        texts = [record["text"] for record in batch]
        vectors = generate_embeddings(texts)

        temp_vector = output / f"batch_{batch_number:05d}.tmp.npy"
        temp_record = output / f"batch_{batch_number:05d}.tmp.jsonl"

        np.save(temp_vector, vectors)

        with temp_record.open("w", encoding="utf-8") as f:
            for record in batch:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")

        temp_vector.replace(vector_file)
        temp_record.replace(record_file)

    # ---------------- BUILD FINAL INDEX ----------------

    print(f"\nBuilding final {name} FAISS index...")

    index = faiss.IndexFlatIP(DIMENSIONS)

    temp_metadata = output / "records.tmp.jsonl"
    temp_index = output / "index.tmp.faiss"

    with temp_metadata.open("w", encoding="utf-8") as metadata_file:

        for batch_number, start in enumerate(
            range(0, total, BATCH_SIZE)
        ):
            batch = records[start:start + BATCH_SIZE]

            vector_file = output / f"batch_{batch_number:05d}.npy"
            record_file = output / f"batch_{batch_number:05d}.jsonl"

            if not valid_cached_batch(
                vector_file, record_file, batch
            ):
                raise RuntimeError(
                    f"Missing or invalid batch {batch_number} "
                    f"for {name}. Run the script again."
                )

            vectors = np.load(vector_file)
            index.add(vectors)

            with record_file.open(encoding="utf-8") as f:
                for line in f:
                    metadata_file.write(line)

    if index.ntotal != total:
        raise RuntimeError(
            f"Index count mismatch: expected {total}, "
            f"got {index.ntotal}"
        )

    faiss.write_index(index, str(temp_index))

    # Publish final files only after successful build.
    temp_metadata.replace(output / "records.jsonl")
    temp_index.replace(output / "index.faiss")

    print(f"\n{name} index completed successfully.")
    print("Vectors indexed:", index.ntotal)
    print("Dimensions:", index.d)
    print("Index:", output / "index.faiss")


# ---------------- RUN ----------------

print("Loaded corpus:")
print("Context chunks:", len(collections["context"]))
print("Unique rules:", len(collections["rules"]))

process_collection("context", collections["context"])
process_collection("rules", collections["rules"])

print("\nFull FAISS indexing completed!")
