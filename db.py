
import sqlite3
import pandas as pd

DB_PATH = "database/sales.db"


def create_database():

    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            Order_ID INTEGER PRIMARY KEY,
            Date TEXT,
            Product TEXT,
            Category TEXT,
            Quantity INTEGER,
            Price REAL,
            Region TEXT,
            Total_Sales REAL
        )
    """)

    conn.commit()
    conn.close()


def save_sales_data(df):

    conn = sqlite3.connect(DB_PATH)

    df.to_sql(
        "sales",
        conn,
        if_exists="append",
        index=False
    )

    conn.close()


def get_sales_data():

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        "SELECT * FROM sales",
        conn
    )

    conn.close()

    df["Date"] = pd.to_datetime(
    df["Date"],
    format="mixed",
    errors="coerce"
)

    return df

def add_sales_record(order_id, date, product, category,
                     quantity, price, region):

    conn = sqlite3.connect(DB_PATH)

    try:
        total_sales = quantity * price

        conn.execute("""
            INSERT INTO sales
            (Order_ID, Date, Product, Category,
             Quantity, Price, Region, Total_Sales)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            order_id, str(date), product, category,
            quantity, price, region, total_sales
        ))

        conn.commit()
        return True, "Sales record added successfully!"

    except sqlite3.IntegrityError:
        return False, "This Order ID already exists."

    finally:
        conn.close()
