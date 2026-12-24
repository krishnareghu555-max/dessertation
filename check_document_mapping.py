
import pandas as pd
from pathlib import Path

PARQUET_FILE = Path(
    r"C:/Users/krish/.cache/huggingface/hub/"
    r"datasets--gratex--GNOTHEIA-synthetic-insurance-dataset-v2/"
    r"snapshots/8ba5f6d854e71bc5e1fb1ebbba8a5f98ad757d74/"
    r"data.parquet"
)

DOCUMENT_FOLDER = Path("data/documents/gnotheia")

df = pd.read_parquet(PARQUET_FILE)

for _, row in df.head(3).iterrows():

    case = row["data"]
    claim_id = str(case["claim"]["claimId"])

    print("\n" + "=" * 60)
    print("Claim ID:", claim_id)
    print("Polycontext ID:", row["id"])

    for doc in case.get("contextDocuments", [])[:3]:

        doc_id = str(doc.get("extractedDocumentId", ""))

        expected = f"{claim_id}_DOC-{doc_id}.txt"

        print("\nExtracted document ID:", repr(doc_id))
        print("Expected filename:", expected)
        print("Expected exists:", (DOCUMENT_FOLDER / expected).exists())

        matches = list(DOCUMENT_FOLDER.glob(f"*{doc_id}*.txt"))

        print("Possible matches:")
        for match in matches[:5]:
            print(match.name)
