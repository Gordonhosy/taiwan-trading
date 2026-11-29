import pandas as pd
import os

# USDTWD parquet
path = "data/usdtwd/daily/2024/01/usdtwd.parquet"
if os.path.exists(path):
    df = pd.read_parquet(path)
    if "close" in df.columns:
        df = df.rename(columns={"close": "open"})
        df.to_parquet(path, index=False)
        print("Renamed USDTWD column close -> open")
    else:
        print("USDTWD already has 'open'")
else:
    print("No local USDTWD file")
