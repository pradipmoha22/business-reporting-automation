
import pandas as pd
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent

SALES_DIR = BASE_DIR / "input" / "sales"
PURCHASES_DIR = BASE_DIR / "input" / "purchases"
STOCK_DIR = BASE_DIR / "input" / "stock"

# Read and combine CSV files
sales_files = list(SALES_DIR.glob("*.csv"))
purchase_files = list(PURCHASES_DIR.glob("*.csv"))
stock_file = STOCK_DIR / "stock.csv"
stock = pd.read_csv(stock_file)

sales = pd.concat(
    [pd.read_csv(file) for file in sales_files],
    ignore_index=True
)

purchases = pd.concat(
    [pd.read_csv(file) for file in purchase_files],
    ignore_index=True
)

# Display basic information
print("SALES DATA")
print("Rows:", len(sales))
print("Columns:", sales.columns.tolist())

print("\nPURCHASE DATA")
print("Rows:", len(purchases))
print("Columns:", purchases.columns.tolist())

print("\nSTOCK DATA")
print("Rows:", len(stock))
print("Columns:", stock.columns.tolist())
print(stock)

# DATA QUALITY VALIDATION

def validate_data(df, id_column, dataset_name):
    print(f"\n{dataset_name} DATA QUALITY CHECK")

    # Missing values
    print("\nMissing values:")
    print(df.isnull().sum())

    # Duplicate records
    print("\nDuplicate IDs:")
    print(df[id_column].duplicated().sum())

    # Amount calculation check
    incorrect_amount = df[
        (df["Quantity"] * df["Rate"] - df["Amount"]).abs() > 0.01
    ]

    print("\nIncorrect Amount records:", len(incorrect_amount))

    # Invalid quantities
    invalid_quantity = df[df["Quantity"] <= 0]

    print("Invalid Quantity records:", len(invalid_quantity))
    


validate_data(sales, "Invoice_No", "SALES")
validate_data(purchases, "Purchase_No", "PURCHASES")
# TOTAL SALES QUANTITY BY PRODUCT

sales_by_product = sales.groupby("Product_Code")["Quantity"].sum()

print("\nTOTAL SALES BY PRODUCT")
print(sales_by_product)
# TOTAL PURCHASE QUANTITY BY PRODUCT

purchases_by_product = purchases.groupby("Product_Code")["Quantity"].sum()

print("\nTOTAL PURCHASES BY PRODUCT")
print(purchases_by_product)
# COMBINE SALES AND PURCHASES

movement = pd.DataFrame({
    "Total_Sales": sales_by_product,
    "Total_Purchases": purchases_by_product
})

print("\nSTOCK MOVEMENT")
print(movement)
# ADD OPENING STOCK TO MOVEMENT

movement = movement.join(
    stock.set_index("Product_Code")["Opening_Stock"]
)

print("\nSTOCK MOVEMENT WITH OPENING STOCK")
print(movement)
# CALCULATE EXPECTED CLOSING STOCK

movement["Expected_Closing_Stock"] = (
    movement["Opening_Stock"]
    + movement["Total_Purchases"]
    - movement["Total_Sales"]
)

print("\nEXPECTED CLOSING STOCK")
print(movement)
# STOCK RECONCILIATION

stock_comparison = stock.set_index("Product_Code")[
    "Recorded_Closing_Stock"
]

movement = movement.join(stock_comparison)

# Calculate stock difference
movement["Stock_Difference"] = (
    movement["Expected_Closing_Stock"]
    - movement["Recorded_Closing_Stock"]
)

print("\nSTOCK RECONCILIATION REPORT")
print(movement)
print("\nSTOCK RECONCILIATION REPORT")
print(movement.to_string())
# RECONCILIATION STATUS

movement["Status"] = movement["Stock_Difference"].apply(
    lambda x: "MATCH" if x == 0 else "MISMATCH"
)

print("\nFINAL STOCK RECONCILIATION REPORT")
print(movement.to_string())
# EXPORT STOCK RECONCILIATION REPORT

OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

report_file = OUTPUT_DIR / "stock_reconciliation_report.xlsx"

movement.to_excel(report_file)

print("\nReport exported successfully!")
print("File location:", report_file)