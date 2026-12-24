from huggingface_hub import hf_hub_download

repo_id = "gratex/GNOTHEIA-synthetic-insurance-dataset-v2"

data_path = hf_hub_download(
    repo_id=repo_id,
    filename="data.parquet",
    repo_type="dataset"
)

rules_path = hf_hub_download(
    repo_id=repo_id,
    filename="rules-dataset.parquet",
    repo_type="dataset"
)

print("DATA FILE:", data_path)
print("RULES FILE:", rules_path)