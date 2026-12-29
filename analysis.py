
import pandas as pd


def calculate_sales_summary(df):

    total_revenue = df["Total_Sales"].sum()

    total_orders = df["Order_ID"].nunique()

    total_quantity = df["Quantity"].sum()

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0 else 0
    )

    return {
        "Total Revenue": total_revenue,
        "Total Orders": total_orders,
        "Total Quantity": total_quantity,
        "Average Order Value": average_order_value
    }


def sales_by_category(df):

    result = df.groupby("Category")["Total_Sales"].sum()

    return result.sort_values(ascending=False)


def sales_by_region(df):

    result = df.groupby("Region")["Total_Sales"].sum()

    return result.sort_values(ascending=False)


def monthly_sales(df):

    result = df.groupby(
        df["Date"].dt.to_period("M")
    )["Total_Sales"].sum()

    return result
