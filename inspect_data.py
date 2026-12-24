import pandas as pd

PARQUET_FILE = "C:/Users/krish/.cache/huggingface/hub/datasets--gratex--GNOTHEIA-synthetic-insurance-dataset-v2/snapshots/8ba5f6d854e71bc5e1fb1ebbba8a5f98ad757d74/data.parquet"

df = pd.read_parquet(PARQUET_FILE)

print("Dataset shape:", df.shape)
print("Columns:", df.columns.tolist())

print("\nFirst row:")
print(df.iloc[0].to_dict())