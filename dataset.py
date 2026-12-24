from huggingface_hub import hf_hub_download

repo = "gratex/GNOTHEIA-synthetic-insurance-dataset-v2"

poly_path = hf_hub_download(
    repo_id=repo,
    filename="data.parquet",
    repo_type="dataset"
)

rules_path = hf_hub_download(
    repo_id=repo,
    filename="rules-dataset.parquet",
    repo_type="dataset"
)

import pandas as pd

polycontexts = pd.read_parquet(poly_path)
rules = pd.read_parquet(rules_path)

print(polycontexts.shape)
print(rules.shape)

print(polycontexts.columns)
print(rules.columns)
import json
import os

os.makedirs("data/documents/gnotheia", exist_ok=True)

for _, row in polycontexts.iterrows():

    case = row["data"]

    claim = case["claim"]
    policy = case["policy"]

    claim_id = claim["claimId"]

    # Extract supporting claim documents
    for doc in case["contextDocuments"]:

        content = doc["extractedDocumentContent"]

        filename = (
            f"data/documents/gnotheia/"
            f"{claim_id}_{doc['extractedDocumentId']}.txt"
        )

        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)

    # Extract applicable insurance rules
    for rule in case["rules"]:

        filename = (
            f"data/documents/gnotheia/"
            f"{claim_id}_rule_{rule['id']}.txt"
        )

        with open(filename, "w", encoding="utf-8") as f:
            f.write(rule["rule"])