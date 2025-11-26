import pandas as pd
import sqlite3
import os

DB_PATH = 'SalesAnalysis.db'
CSV_PATH = 'assignmentData.csv'
OUT_WORKBOOK = 'SalesReports.xlsx'

# Connect to the database
conn = sqlite3.connect(DB_PATH)

# Make sure table exists (optional if you're always loading CSV to replace it)
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS SalesData (
    ENTRY_ID INT,
    SALES_REP_ID INT,
    SALES_REP TEXT,
    CUSTOMER_ID INT,
    CUSTOMER_CODE TEXT,
    CUSTOMER_NAME TEXT,
    SKU_NAME TEXT,
    UNIT_SOLD INT,
    TOTAL_VALUE_SOLD REAL,
    CHECKIN_TIME TEXT,
    CHECKOUT_TIME TEXT
);
""")
conn.commit()

# Load CSV into the SalesData table
try:
    df_csv = pd.read_csv(CSV_PATH)
    df_csv.to_sql('SalesData', conn, if_exists='replace', index=False)
    print("Data loaded successfully into SalesData table.")
except Exception as e:
    print(f"Error loading data: {e}")

# Verify tables in the database
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables in the database:", tables)

# Define SQL queries
queries = {
    "Top_10_SKUs_Quantity": """
        SELECT SKU_NAME, SUM(UNIT_SOLD) AS TotalQuantity
        FROM SalesData
        GROUP BY SKU_NAME
        ORDER BY TotalQuantity DESC
        LIMIT 10;
    """,
    "Top_10_SKUs_Value": """
        SELECT SKU_NAME, SUM(TOTAL_VALUE_SOLD) AS TotalValue
        FROM SalesData
        GROUP BY SKU_NAME
        ORDER BY TotalValue DESC
        LIMIT 10;
    """,
    "Top_10_Customers": """
        SELECT CUSTOMER_ID, SUM(TOTAL_VALUE_SOLD) AS TotalValue
        FROM SalesData
        GROUP BY CUSTOMER_ID
        ORDER BY TotalValue DESC
        LIMIT 10;
    """,
    "Top_10_SalesReps_Value": """
        SELECT SALES_REP_ID, SUM(TOTAL_VALUE_SOLD) AS TotalValue
        FROM SalesData
        GROUP BY SALES_REP_ID
        ORDER BY TotalValue DESC
        LIMIT 10;
    """,
    "Top_10_SalesReps_Time": """
        SELECT SALES_REP_ID,
               SUM(julianday(CHECKOUT_TIME) - julianday(CHECKIN_TIME)) * 24 AS TotalTimeHours
        FROM SalesData
        GROUP BY SALES_REP_ID
        ORDER BY TotalTimeHours DESC
        LIMIT 10;
    """,
    "Top_3_SalesReps": """
        SELECT SALES_REP_ID
        FROM SalesData
        GROUP BY SALES_REP_ID
        ORDER BY SUM(TOTAL_VALUE_SOLD) DESC
        LIMIT 3;
    """
}

# Write all query results into one multi-sheet workbook
written_any = False
used_sheet_names = set()

def make_unique_sheet_name(name, used):
    base = name[:31]  # Excel sheet name max length is 31
    candidate = base
    i = 1
    while candidate in used:
        # keep it short
        suffix = f"_{i}"
        candidate = (base[:31 - len(suffix)]) + suffix
        i += 1
    used.add(candidate)
    return candidate

# try:
#     with pd.ExcelWriter(OUT_WORKBOOK, engine='openpyxl') as writer:
#         for sheet_name, query in queries.items():
#             try:
#                 df_q = pd.read_sql_query(query, conn)
#                 if not df_q.empty:
#                     safe_name = make_unique_sheet_name(sheet_name, used_sheet_names)
#                     df_q.to_excel(writer, sheet_name=safe_name, index=False)
#                     written_any = True
#                     # also save individual files if you still want them:
#                     individual_file = f"{sheet_name.replace(' ', '_')}_Report.xlsx"
#                     df_q.to_excel(individual_file, index=False)
#                     print(f"Generated: {individual_file} and added sheet '{safe_name}' to {OUT_WORKBOOK}")
#                 else:
#                     print(f"No data for query: {sheet_name}")
#             except Exception as qe:
#                 print(f"Error executing query {sheet_name}: {qe}")

#         # If nothing was written, add a placeholder sheet to avoid openpyxl error
#         if not written_any:
#             pd.DataFrame({"Message": ["No data available"]}).to_excel(writer, sheet_name="Placeholder", index=False)
#             print(f"No query returned data. Placeholder sheet written to {OUT_WORKBOOK}")

# except Exception as e:
#     print("Error writing Excel workbook:", e)

# Generate detailed reports for Top 3 Sales Representatives (individual workbooks)

try:
    top_3_reps = pd.read_sql_query(queries["Top_3_SalesReps"], conn)
    if top_3_reps.empty:
        print("No top 3 sales reps found (no data).")
    else:
        for _, row in top_3_reps.iterrows():
            sales_rep_id = row['SALES_REP_ID']
            rep_filename = f"SalesRep_{sales_rep_id}_Report.xlsx"
            with pd.ExcelWriter(rep_filename, engine='openpyxl') as rep_writer:
                # Day-wise Transactions (guard division by zero)
                transactions_query = f"""
                SELECT SKU_NAME,
                       CASE WHEN UNIT_SOLD > 0 THEN TOTAL_VALUE_SOLD * 1.0 / UNIT_SOLD ELSE NULL END AS PricePerUnit,
                       UNIT_SOLD, TOTAL_VALUE_SOLD, CHECKIN_TIME, CHECKOUT_TIME
                FROM SalesData
                WHERE SALES_REP_ID = ?
                ORDER BY CHECKIN_TIME;
                """
                transactions = pd.read_sql_query(transactions_query, conn, params=(sales_rep_id,))
                transactions.to_excel(rep_writer, sheet_name="Day-wise Transactions", index=False)

                # Summary Report
                summary_query = f"""
                SELECT DATE(CHECKIN_TIME) AS Date,
                       SUM(UNIT_SOLD) AS TotalQuantitySold,
                       SUM(TOTAL_VALUE_SOLD) AS TotalValueSold,
                       COUNT(DISTINCT SKU_NAME) AS UniqueSKUsSold,
                       COUNT(DISTINCT CUSTOMER_ID) AS UniqueCustomersServed,
                       COUNT(*) AS VisitsMade,
                       (CASE WHEN COUNT(*)>0 THEN (COUNT(DISTINCT CUSTOMER_ID) * 100.0 / COUNT(*)) ELSE 0 END) AS ConversionPercentage,
                       SUM(julianday(CHECKOUT_TIME) - julianday(CHECKIN_TIME)) * 24 AS TotalTimeHours
                FROM SalesData
                WHERE SALES_REP_ID = ?
                GROUP BY DATE(CHECKIN_TIME)
                ORDER BY DATE(CHECKIN_TIME);
                """
                summary = pd.read_sql_query(summary_query, conn, params=(sales_rep_id,))
                summary.to_excel(rep_writer, sheet_name="Summary Report", index=False)

            print(f"Generated detailed report: {rep_filename}")

except Exception as e:
    print(f"Error generating detailed reports: {e}")

# Close the database connection
conn.close()
print("All done.")
