# Business Reporting Automation

An end-to-end business reporting project that combines Python, Pandas, PostgreSQL, SQL, Power Query and Power BI to turn sales, purchase and stock files into useful business reports.

## Project Overview

Small businesses often receive sales, purchase and stock data in separate CSV or Excel exports. Preparing monthly reports manually can take time and make it harder to spot stock differences.

This project demonstrates a reporting workflow that:

- Reads and combines sales and purchase CSV files.
- Validates imported data using Python and Pandas.
- Loads sales, purchase and stock data into PostgreSQL.
- Uses SQL queries to prepare business reports.
- Calculates expected closing stock and compares it with recorded closing stock.
- Presents sales, purchases and stock information in a Power BI dashboard.

> **Important:** The stock reconciliation highlights differences for investigation. It does not automatically adjust inventory or determine the cause of a mismatch.

## Technology Stack

- **Python 3** — data import and validation
- **Pandas** — reading, combining and processing tabular data
- **PostgreSQL** — relational database storage
- **SQL** — business reporting and stock reconciliation
- **Power Query** — data preparation
- **Power BI** — dashboard and visual reporting
- **Git and GitHub** — version control and project hosting

## Workflow

```text
Sales CSV files ─────┐
                     ├──> Python + Pandas ──> PostgreSQL ──> SQL reports
Purchase CSV files ──┤                                      │
                     │                                      v
Stock CSV file ──────┘                                  Power BI
                                                       Dashboard
```

## Project Structure

```text
Business_Reporting_Automation/
│
├── input/                         # Local source files (not committed)
│   ├── sales/
│   ├── purchases/
│   └── stock/
│
├── output/                        # Generated files (not committed)
│
├── python/
│   ├── check_hash.py
│   ├── import_to_postgres2.py
│   ├── register_existing_files.py
│   ├── rows.py
│   └── validate_data.py
│
├── sql/
│   ├── 01_product_sales.sql
│   ├── 02_product_purchases.sql
│   ├── 03_stock_reconciliation.sql
│   ├── 04_monthly_sales.sql
│   └── 05_monthly_purchases.sql
│
├── Business_Reporting_Dashboard.pbix.pbix
├── Cleaned_Stock.pbix
├── February_Combine_Purchases.pbix
├── Sales_report.pbix
├── .gitignore
└── README.md
```

The `input/` and `output/` folders are excluded from Git to avoid publishing source business data and generated reports. Add your own local source files in the expected folders before running the workflow.

## Expected Input Data

The source files should follow the column layouts used by the project.

### Sales CSV

```text
Date,Invoice_No,Product_Code,Customer_ID,Quantity,Rate,Amount
```

### Purchases CSV

```text
Date,Purchase_No,Product_Code,Supplier_ID,Quantity,Rate,Amount
```

### Stock CSV

```text
Product_Code,Product_Name,Opening_Stock,Recorded_Closing_Stock
```

Use consistent product codes across sales, purchases and stock files. The opening stock, purchases, sales and recorded closing stock must refer to the same reporting period for a meaningful reconciliation.

## Main Reports

The SQL scripts prepare these reports:

| SQL file | Purpose |
|---|---|
| `01_product_sales.sql` | Product-wise sales |
| `02_product_purchases.sql` | Product-wise purchases |
| `03_stock_reconciliation.sql` | Expected versus recorded closing stock |
| `04_monthly_sales.sql` | Monthly sales |
| `05_monthly_purchases.sql` | Monthly purchases |

The stock calculation is:

```text
Expected Closing Stock = Opening Stock + Purchase Quantity - Sales Quantity
Difference = Recorded Closing Stock - Expected Closing Stock
```

A non-zero difference is an exception to review. It may arise from timing differences, missing transactions, data-entry issues, returns, adjustments or other operational reasons; the report does not assume which cause applies.

## Dashboard

The Power BI dashboard is designed to present:

- Total sales
- Total purchases
- Quantity sold
- Quantity purchased
- Stock mismatch count
- Monthly sales and purchases
- Product-wise sales and purchases
- Expected versus recorded closing stock

Open `Business_Reporting_Dashboard.pbix.pbix` in Power BI Desktop. If the report asks for a data source or credentials, configure the PostgreSQL connection for your own environment and refresh the data.

## Setup and Running

This repository contains the project code and report files. It does not include source business data, database credentials or the local database connection file.

1. Install Python and the Python packages used by the scripts (including Pandas and the PostgreSQL driver configured in your local environment).
2. Install and start PostgreSQL.
3. Create/configure the project database and tables using the database setup used by the importer.
4. Create your own local `python/connection.py` connection configuration. This file is intentionally excluded from Git because it contains database credentials. Do not commit passwords, connection strings or `.env` files.
5. Place your sales CSV files in `input/sales/`, purchase CSV files in `input/purchases/`, and the stock CSV at the path expected by the importer (`input/stock/stock.csv`).
6. Run the validation script from the project root:

   ```powershell
   python .\python\validate_data.py
   ```

7. Run the database importer from the project root:

   ```powershell
   python .\python\import_to_postgres2.py
   ```

8. Execute the SQL reports in the `sql/` folder using your PostgreSQL client.
9. Open the Power BI dashboard, configure its data source if required, and refresh it.

> The exact database setup, connection module and package versions depend on your local environment. Configure these locally before running the importer; credentials are deliberately not included in this public repository.

## Data Import Notes and Current Limitations

- The import history uses a SHA-256 hash to recognize an exact repeat of a file. It detects identical file contents; it does **not** perform row-level duplicate detection.
- If a new export contains old transactions plus additional transactions, its file hash will differ. Importing it may duplicate transactions already stored. Review the export and database before re-importing.
- The stock input is treated as a current snapshot by the importer. Replacing the stock snapshot should be done deliberately.
- Reconciliation is meaningful only when opening stock, purchases, sales and recorded closing stock cover the same period and use consistent units.
- A mismatch is a flag for investigation, not proof of a particular error.

## Security and Repository Hygiene

The `.gitignore` file excludes local input/output data, Python cache files, environment files and `python/connection.py`.

Before committing future changes, check:

```powershell
git status
```

Never publish real customer, supplier or transaction data, database passwords, API keys or private connection details.

## Future Improvements

Possible next improvements include:

- Add a safe example configuration file with placeholder values.
- Document database schema creation and package installation.
- Add automated tests for data validation and reconciliation.
- Add row-level duplicate handling when reliable transaction-line identifiers are available.
- Add sanitized dashboard screenshots and sample input data.

## Author

**Pradip Mohalkar**

GitHub: [@pradipmoha22](https://github.com/pradipmoha22)

---

This project is a portfolio demonstration. Validate results against the source accounting records before using reports for operational or financial decisions.
