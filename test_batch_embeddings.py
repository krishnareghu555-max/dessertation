
import json
import os
import numpy as np
from google import genai
from google.genai import types

# Configuration
CHUNKS_FILE = "data/chunks/chunks.jsonl"
MODEL = "gemini-embedding-001"
DIMENSIONS = 768
BATCH_SIZE = 10

# Check API key
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is not configured")

client = genai.Client(api_key=api_key)

# Load 10 context chunks
records = []

with open(CHUNKS_FILE, "r", encoding="utf-8") as f:
    for line in f:
        record = json.loads(line)

        if record["source_type"] == "context_document":
            records.append(record)

        if len(records) == BATCH_SIZE:
            break

if not records:
    raise ValueError("No context chunks found")

texts = [record["text"] for record in records]

print("Chunks loaded:", len(texts))

# Generate embeddings in one API call
response = client.models.embed_content(
    model=MODEL,
    contents=texts,
    config=types.EmbedContentConfig(
        task_type="RETRIEVAL_DOCUMENT",
        output_dimensionality=DIMENSIONS
    )
)

embeddings = np.array(
    [item.values for item in response.embeddings],
    dtype=np.float32
)

print("\n--- Batch Embedding Results ---")
print("Input chunks:", len(texts))
print("Generated vectors:", len(embeddings))
print("Vector dimensions:", embeddings.shape[1])
print("Data type:", embeddings.dtype)

assert len(embeddings) == len(records)
assert embeddings.shape == (BATCH_SIZE, DIMENSIONS)

# Save temporary test output
np.save("data/test_embeddings.npy", embeddings)

with open("data/test_embedding_records.json", "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

print("\nBatch embedding test successful!")
