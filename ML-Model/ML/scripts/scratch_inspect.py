import os
import pandas as pd
import numpy as np

datasets = {
    "customer_kmeans_full": r"D:\Cognizant-NPN\Datasets\customer_kmeans_full.csv",
    "customer_kmeans_output": r"D:\Cognizant-NPN\Datasets\customer_kmeans_output.csv",
    "campaign_history_training_ready": r"D:\Cognizant-NPN\Datasets\campaign_history_training_ready.csv",
    "banking_products_catalog": r"D:\Cognizant-NPN\Datasets\banking_products_catalog.csv",
}

for name, path in datasets.items():
    print(f"=== {name} ===")
    if not os.path.exists(path):
        print(f"File not found: {path}")
        continue
    
    size_mb = os.path.getsize(path) / (1024 * 1024)
    print(f"Path: {path}")
    print(f"Size: {size_mb:.2f} MB")
    
    df = pd.read_csv(path, nrows=5)
    print(f"Columns count: {len(df.columns)}")
    print(f"Columns: {list(df.columns)}")
    print("-" * 50)
