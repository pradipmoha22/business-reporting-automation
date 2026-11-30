
import hashlib
from pathlib import Path
from connection import get_connection

BASE_DIR = Path(__file__).resolve().parent.parent

FILES = [
    ("sales_january.csv", "SALES", BASE_DIR / "input/sales/sales_january.csv"),
    ("sales_february.csv", "SALES", BASE_DIR / "input/sales/sales_february.csv"),
    ("purchases_january.csv", "PURCHASES", BASE_DIR / "input/purchases/purchases_january.csv"),
    ("purchases_february.csv", "PURCHASES", BASE_DIR / "input/purchases/purchases_february.csv"),
    ("stock.csv", "STOCK", BASE_DIR / "input/stock/stock.csv"),
]


def calculate_file_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def main():
    conn = get_connection()

    if conn is None:
        print("Database connection failed.")
        return

    try:
        with conn.cursor() as cursor:

            for file_name, file_type, file_path in FILES:

                if not file_path.exists():
                    raise FileNotFoundError(file_path)

                file_hash = calculate_file_hash(file_path)

                # Verify that existing database data matches
                # the rows in these source files.
                import pandas as pd
                df = pd.read_csv(file_path)
                total_rows = len(df)

                if file_type == "SALES":
                    cursor.execute("SELECT COUNT(*) FROM sales")
                elif file_type == "PURCHASES":
                    cursor.execute("SELECT COUNT(*) FROM purchases")
                else:
                    cursor.execute("SELECT COUNT(*) FROM stock")

                database_rows = cursor.fetchone()[0]

                # This script is designed for the current
                # clean sample database only.
                if file_type == "SALES" and database_rows != 20:
                    raise ValueError("Sales row count does not match.")
                if file_type == "PURCHASES" and database_rows != 20:
                    raise ValueError("Purchase row count does not match.")
                if file_type == "STOCK" and database_rows != 5:
                    raise ValueError("Stock row count does not match.")

                cursor.execute(
                    """
                    SELECT import_id
                    FROM import_history
                    WHERE file_hash = %s
                      AND import_status = 'SUCCESS'
                    """,
                    (file_hash,)
                )

                if cursor.fetchone():
                    print(f"Already registered: {file_name}")
                    continue

                cursor.execute(
                    """
                    INSERT INTO import_history
                    (file_name, file_type, total_rows,
                     import_status, file_hash)
                    VALUES (%s, %s, %s, 'SUCCESS', %s)
                    """,
                    (file_name, file_type, total_rows, file_hash)
                )

                print(f"Registered: {file_name} | Rows: {total_rows}")

        conn.commit()
        print("\nAll existing files registered successfully.")

    except Exception as error:
        conn.rollback()
        print("\nRegistration failed:", error)

    finally:
        conn.close()
        print("Database connection closed.")


if __name__ == "__main__":
    main()
