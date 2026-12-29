
import pandas as pd

def load_and_clean_data(file_path):

    # Load CSV file
    df = pd.read_csv(file_path)

    print("Original Dataset:")
    print(df)

    # Remove duplicate records
    df = df.drop_duplicates()

    # Convert date column
    df["Date"] = pd.to_datetime(
        df["Date"], errors="coerce"
    )

    # Convert numeric columns
    numeric_columns = ["Quantity", "Price"]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    # Remove rows with missing essential values
    df = df.dropna(
        subset=["Order_ID", "Date"]
    )

    # Fill missing text values
    df["Product"] = df["Product"].fillna("Unknown")
    df["Category"] = df["Category"].fillna("Unknown")
    df["Region"] = df["Region"].fillna("Unknown")

    # Fill missing numerical values
    for column in numeric_columns:
        df[column] = df[column].fillna(
            df[column].median()
        )

    # Calculate total sales
    df["Total_Sales"] = df["Quantity"] * df["Price"]

    return df
