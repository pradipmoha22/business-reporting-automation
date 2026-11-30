import pandas as pd
import os

folder = r"E:\Business_Reporting_Automation\input"

files = [
    r"sales\sales_january.csv",
    r"sales\sales_february.csv",
    r"purchases\purchases_january.csv",
    r"purchases\purchases_february.csv",
    r"stock\stock.csv"
]

for file in files:
    path = os.path.join(folder, file)
    df = pd.read_csv(path)

    print(file, "=", len(df), "rows")