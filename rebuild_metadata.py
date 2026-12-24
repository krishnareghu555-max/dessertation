
import pandas as pd
import json
from pathlib import Path

# Update this path if data.parquet is stored elsewhere
PARQUET_FILE = Path("C:/Users/krish/.cache/huggingface/hub/datasets--gratex--GNOTHEIA-synthetic-insurance-dataset-v2/snapshots/8ba5f6d854e71bc5e1fb1ebbba8a5f98ad757d74/data.parquet")

DOCUMENT_FOLDER = Path("data/documents/gnotheia")

df = pd.read_parquet(PARQUET_FILE)

metadata_created = 0
missing_files = 0


def write_metadata(filename, metadata):

    global metadata_created, missing_files

    txt_path = DOCUMENT_FOLDER / filename

    if not txt_path.exists():
        missing_files += 1
        return

    # Same basename, but .meta.json extension
    meta_path = txt_path.with_suffix(".meta.json")

    meta_path.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8"
    )

    metadata_created += 1


for _, row in df.iterrows():

    case = row["data"]

    claim = case.get("claim", {})
    policy = case.get("policy", {})

    claim_id = str(claim.get("claimId", "UNKNOWN"))
    polycontext_id = str(row["id"])

    policy_id = policy.get("policyId", "")
    product = policy.get("product", "")

    # --------------------------------
    # 1. Context document metadata
    # --------------------------------

    for doc in case.get("contextDocuments", []):

        doc_id = str(doc.get("extractedDocumentId", ""))
        doc_type = doc.get("documentType", "unknown")

        filename = f"{claim_id}_{doc_id}.txt"

        metadata = {
            "document_id": doc_id,
            "claim_id": claim_id,
            "polycontext_id": polycontext_id,
            "policy_id": policy_id,
            "product": product,
            "doc_type": "context_document",
            "document_type": doc_type,
            "source_dataset": "GNOTHEIA_V2"
        }

        write_metadata(filename, metadata)

    # --------------------------------
    # 2. Claim-associated rule metadata
    # --------------------------------

    for rule in case.get("rules", []):

        rule_id = str(rule.get("id", ""))

        filename = f"{claim_id}_rule_{rule_id}.txt"

        metadata = {
            "document_id": f"{claim_id}_rule_{rule_id}",
            "claim_id": claim_id,
            "polycontext_id": polycontext_id,
            "policy_id": policy_id,
            "product": product,
            "doc_type": "claim_rule",
            "rule_id": rule_id,
            "source_dataset": "GNOTHEIA_V2"
        }

        write_metadata(filename, metadata)


print("\nMetadata reconstruction completed.")
print("Metadata files created:", metadata_created)
print("Matching text files not found:", missing_files)

print(
    "Existing metadata files:",
    len(list(DOCUMENT_FOLDER.glob("*.meta.json")))
)
