
import json
from pathlib import Path

import faiss
import numpy as np
from google import genai
from google.genai import types
import os

PROJECT_DIR = Path(__file__).resolve().parent
DIMENSIONS = 768
MODEL_NAME = "gemini-embedding-001"

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def search(category, query, top_k=5):
    folder = PROJECT_DIR / "data" / "faiss" / category

    index = faiss.read_index(str(folder / "index.faiss"))

    records = []
    with open(folder / "records.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))

    response = client.models.embed_content(
        model=MODEL_NAME,
        contents=query,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=DIMENSIONS
        )
    )

    query_vector = np.asarray(
        [response.embeddings[0].values],
        dtype=np.float32
    )

    faiss.normalize_L2(query_vector)

    scores, indices = index.search(query_vector, top_k)

    print(f"\n--- {category.upper()} RESULTS ---")

    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue

        record = records[idx]

        print(f"\nScore: {score:.4f}")
        print(f"Chunk ID: {record.get('chunk_id')}")
        print(f"Source: {record.get('source_document')}")
        print(f"Text: {record.get('text', '')[:500]}")

query = "What evidence supports the reported robbery incident?"

search("context", query)
search("rules", query)
