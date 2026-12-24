import pandas as pd

PARQUET_FILE = "C:/Users/krish/.cache/huggingface/hub/datasets--gratex--GNOTHEIA-synthetic-insurance-dataset-v2/snapshots/8ba5f6d854e71bc5e1fb1ebbba8a5f98ad757d74/data.parquet"



df = pd.read_parquet(PARQUET_FILE)

row = df.iloc[0].to_dict()
data = row["data"]

print("Top-level columns:", df.columns.tolist())
print("\nPolycontext ID:", row["id"])

print("\nClaim ID:")
print(data["claim"].get("claimId"))

print("\nPolicy ID:")
print(data["policy"].get("policyId"))

documents = data.get("contextDocuments", [])

print("\nContext document count:", len(documents))

if len(documents) > 0:
    print("\nFirst context document:")
    print(documents[0])

print("\nNumber of associated rules:", len(data.get("rules", [])))

if len(data.get("rules", [])) > 0:
    print("\nFirst associated rule:")
    print(data["rules"][0])

print("\nSummary:")
print(data.get("summary"))
