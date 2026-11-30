
import hashlib
from pathlib import Path

import pandas as pd

from connection import get_connection


BASE_DIR = Path(__file__).resolve().parent.parent
FILES = []

# Automatically detect all sales CSV files
for file_path in (BASE_DIR / "input" / "sales").glob("*.csv"):
    FILES.append({
        "name": file_path.name,
        "type": "SALES",
        "path": file_path
    })

# Automatically detect all purchase CSV files
for file_path in (BASE_DIR / "input" / "purchases").glob("*.csv"):
    FILES.append({
        "name": file_path.name,
        "type": "PURCHASES",
        "path": file_path
    })

# Add current stock snapshot
stock_path = BASE_DIR / "input" / "stock" / "stock.csv"

FILES.append({
    "name": stock_path.name,
    "type": "STOCK",
    "path": stock_path
})


REQUIRED_COLUMNS = {
    "SALES": [
        "Date", "Invoice_No", "Product_Code",
        "Customer_ID", "Quantity", "Rate", "Amount"
    ],
    "PURCHASES": [
        "Date", "Purchase_No", "Product_Code",
        "Supplier_ID", "Quantity", "Rate", "Amount"
    ],
    "STOCK": [
        "Product_Code", "Product_Name",
        "Opening_Stock", "Recorded_Closing_Stock"
    ],
}


def calculate_file_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def is_file_already_imported(cursor, file_hash):
    cursor.execute(
        """
        SELECT import_id
        FROM import_history
        WHERE file_hash = %s
          AND import_status = 'SUCCESS'
        LIMIT 1
        """,
        (file_hash,)
    )

    return cursor.fetchone() is not None


def read_and_validate_csv(file_path, file_type):

    df = pd.read_csv(file_path)

    required = REQUIRED_COLUMNS[file_type]

    missing_columns = [
        column for column in required
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    if df.empty:
        raise ValueError("CSV file contains no records.")

    df = df[required].copy()

    if file_type in ["SALES", "PURCHASES"]:

        date_column = "Date"

        df[date_column] = pd.to_datetime(
            df[date_column],
            errors="coerce"
        )

        if df[date_column].isna().any():
            raise ValueError("Invalid or missing dates found.")

        numeric_columns = ["Quantity", "Rate", "Amount"]

    else:
        numeric_columns = [
            "Opening_Stock",
            "Recorded_Closing_Stock"
        ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        if df[column].isna().any():
            raise ValueError(
                f"Invalid numeric values in {column}"
            )

    if file_type in ["SALES", "PURCHASES"]:

        if (df["Quantity"] <= 0).any():
            raise ValueError("Quantity must be greater than zero.")

        if (df["Rate"] < 0).any() or (df["Amount"] < 0).any():
            raise ValueError("Rate and Amount cannot be negative.")

    else:
        if (df[numeric_columns] < 0).any().any():
            raise ValueError("Stock values cannot be negative.")

    if df[["Product_Code"]].isna().any().any():
        raise ValueError("Product_Code cannot be empty.")

    return df


def insert_sales(cursor, df):

    query = """
        INSERT INTO sales
        (
            sale_date,
            invoice_no,
            product_code,
            customer_id,
            quantity,
            rate,
            amount
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    records = [
        (
            row.Date.date(),
            str(row.Invoice_No),
            str(row.Product_Code),
            None if pd.isna(row.Customer_ID) else str(row.Customer_ID),
            float(row.Quantity),
            float(row.Rate),
            float(row.Amount)
        )
        for row in df.itertuples(index=False)
    ]

    cursor.executemany(query, records)


def insert_purchases(cursor, df):

    query = """
        INSERT INTO purchases
        (
            purchase_date,
            purchase_no,
            product_code,
            supplier_id,
            quantity,
            rate,
            amount
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    records = [
        (
            row.Date.date(),
            str(row.Purchase_No),
            str(row.Product_Code),
            None if pd.isna(row.Supplier_ID) else str(row.Supplier_ID),
            float(row.Quantity),
            float(row.Rate),
            float(row.Amount)
        )
        for row in df.itertuples(index=False)
    ]

    cursor.executemany(query, records)


def insert_stock(cursor, df):

    # Stock is treated as a current snapshot.
    # Replace the previous snapshot with the new one.

    cursor.execute("DELETE FROM stock")

    query = """
        INSERT INTO stock
        (
            product_code,
            product_name,
            opening_stock,
            recorded_closing_stock
        )
        VALUES (%s, %s, %s, %s)
    """

    records = [
        (
            str(row.Product_Code),
            str(row.Product_Name),
            float(row.Opening_Stock),
            float(row.Recorded_Closing_Stock)
        )
        for row in df.itertuples(index=False)
    ]

    cursor.executemany(query, records)


def process_file(conn, file_info):

    file_name = file_info["name"]
    file_type = file_info["type"]
    file_path = file_info["path"]

    print(f"\nProcessing: {file_name}")

    try:

        if not file_path.exists():
            raise FileNotFoundError(file_path)

        file_hash = calculate_file_hash(file_path)

        with conn.cursor() as cursor:

            if is_file_already_imported(cursor, file_hash):
                conn.rollback()
                print("SKIPPED: File already imported.")
                return "SKIPPED"

            df = read_and_validate_csv(file_path, file_type)

            if file_type == "SALES":
                insert_sales(cursor, df)

            elif file_type == "PURCHASES":
                insert_purchases(cursor, df)

            elif file_type == "STOCK":
                insert_stock(cursor, df)

            cursor.execute(
                """
                INSERT INTO import_history
                (
                    file_name,
                    file_type,
                    total_rows,
                    import_status,
                    file_hash
                )
                VALUES (%s, %s, %s, 'SUCCESS', %s)
                """,
                (
                    file_name,
                    file_type,
                    len(df),
                    file_hash
                )
            )

        conn.commit()

        print(f"SUCCESS: {len(df)} rows imported.")
        return "SUCCESS"

    except Exception as error:

        conn.rollback()

        print(f"FAILED: {file_name}")
        print(f"Reason: {error}")

        return "FAILED"


def main():

    conn = get_connection()

    if conn is None:
        print("Database connection failed.")
        return

    results = {
        "SUCCESS": 0,
        "SKIPPED": 0,
        "FAILED": 0
    }

    try:

        print("\nBUSINESS REPORTING AUTOMATION")
        print("=" * 45)

        for file_info in FILES:

            result = process_file(conn, file_info)
            results[result] += 1

        print("\nIMPORT SUMMARY")
        print("=" * 45)

        for status, count in results.items():
            print(f"{status}: {count}")

    finally:

        conn.close()
        print("\nDatabase connection closed.")


if __name__ == "__main__":
    main()
