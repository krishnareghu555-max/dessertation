
import pickle
import re

def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def load_index(path):
    with open(path, "rb") as f:
        return pickle.load(f)


context_data = load_index("data/indexes/bm25/context_bm25.pkl")
rules_data = load_index("data/indexes/bm25/rules_bm25.pkl")

context_index = context_data["index"]
context_records = context_data["records"]

rules_index = rules_data["index"]
rules_records = rules_data["records"]


def search(index, records, query, claim_id, top_k=5):
    tokens = tokenize(query)

    scores = index.get_scores(tokens)

    results = []

    for i, score in enumerate(scores):
        if score <= 0:
            continue

        record = records[i]
        metadata = record.get("metadata", {})

        # Context document filtering
        if record["source_type"] == "context_document":
            if metadata.get("claim_id") != claim_id:
                continue

        # Rule association filtering
        elif record["source_type"] == "claim_rule":
            associations = metadata.get("associations", [])
            if not any(
                str(a.get("claim_id")) == str(claim_id)
                for a in associations
            ):
                continue

        results.append((score, record))

    results.sort(key=lambda x: x[0], reverse=True)

    return results[:top_k]


claim_id = "260000001"
query = "What evidence supports the reported robbery incident?"

print("\n--- CONTEXT DOCUMENT RESULTS ---")

context_results = search(
    context_index,
    context_records,
    query,
    claim_id
)

for score, record in context_results:
    print("\nScore:", round(float(score), 4))
    print("Document:", record["source_document"])
    print("Type:", record["metadata"].get("document_type"))
    print("Text:", record["text"][:300])


print("\n--- CLAIM RULE RESULTS ---")

rule_results = search(
    rules_index,
    rules_records,
    query,
    claim_id
)

for score, record in rule_results:
    print("\nScore:", round(float(score), 4))
    print("Rule ID:", record["metadata"].get("rule_id"))
    print("Text:", record["text"][:300])
