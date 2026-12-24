
import json
import pickle
import re
from pathlib import Path

from rank_bm25 import BM25Okapi

CHUNKS_FILE = Path("data/chunks/chunks.jsonl")
INDEX_DIR = Path("data/indexes/bm25")

INDEX_DIR.mkdir(parents=True, exist_ok=True)


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


# Load all chunks
with CHUNKS_FILE.open(encoding="utf-8") as f:
    chunks = [json.loads(line) for line in f]


# Separate the two collections
context_chunks = [
    c for c in chunks
    if c["source_type"] == "context_document"
]

rule_chunks = [
    c for c in chunks
    if c["source_type"] == "claim_rule"
]


def build_index(records, filename):

    tokenized_corpus = [
        tokenize(record["text"])
        for record in records
    ]

    index = BM25Okapi(tokenized_corpus)

    output = {
        "index": index,
        "records": records
    }

    with (INDEX_DIR / filename).open("wb") as f:
        pickle.dump(output, f)

    print(f"\nCreated: {filename}")
    print("Documents indexed:", len(records))


build_index(context_chunks, "context_bm25.pkl")
build_index(rule_chunks, "rules_bm25.pkl")

print("\nBM25 indexing completed.")
