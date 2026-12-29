
import streamlit as st

from modules.auth import (
    create_users_table,
    register_user,
    login_user
)

from database.db import (
    create_database,
    save_sales_data,
    get_sales_data
)

from modules.datacleaning import load_and_clean_data

from modules.analysis import (
    calculate_sales_summary,
    sales_by_category,
    sales_by_region,
    monthly_sales
)


# -------------------------
# PAGE CONFIGURATION
# -------------------------

st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)


# -------------------------
# AUTHENTICATION SETUP
# -------------------------

create_users_table()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""


# -------------------------
# LOGIN AND REGISTRATION
# -------------------------

if not st.session_state.logged_in:

    st.title("📊 Sales Analytics Dashboard")
    st.write("Welcome! Login or create an account to continue.")

    login_tab, register_tab = st.tabs(["Login", "Register"])

    # LOGIN PAGE

    with login_tab:

        st.subheader("User Login")

        email = st.text_input(
            "Email Address",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):

            if not email or not password:
                st.warning("Please enter email and password.")

            else:
                user = login_user(email.strip(), password)

                if user:
                    st.session_state.logged_in = True
                    st.session_state.username = user

                    st.success("Login successful!")
                    st.rerun()

                else:
                    st.error("Invalid email or password.")

    # REGISTRATION PAGE

    with register_tab:

        st.subheader("Create New Account")

        name = st.text_input(
            "Full Name",
            key="register_name"
        )

        new_email = st.text_input(
            "Email Address",
            key="register_email"
        )

        new_password = st.text_input(
            "Password",
            type="password",
            key="register_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="confirm_password"
        )

        if st.button("Register", use_container_width=True):

            if not name.strip() or not new_email.strip() or not new_password:
                st.warning("Please fill in all fields.")

            elif "@" not in new_email or "." not in new_email:
                st.warning("Please enter a valid email address.")

            elif len(new_password) < 8:
                st.warning("Password must contain at least 8 characters.")

            elif new_password != confirm_password:
                st.error("Passwords do not match.")

            else:
                success = register_user(
                    name.strip(),
                    new_email.strip().lower(),
                    new_password
                )

                if success:
                    st.success("Account created successfully! Please login.")

                else:
                    st.error("This email is already registered.")

    # STOP DASHBOARD UNTIL LOGIN

    st.stop()


# -------------------------
# DASHBOARD
# -------------------------

st.title("📊 Sales Data Analysis Dashboard")
st.write("Interactive Business Sales Analysis")


# -------------------------
# USER SIDEBAR
# -------------------------

st.sidebar.success(
    f"Welcome, {st.session_state.username}"
)

if st.sidebar.button("Logout", use_container_width=True):

    st.session_state.logged_in = False
    st.session_state.username = ""

    st.rerun()


# -------------------------
# LOAD DATABASE
# -------------------------

try:

    create_database()

    csv_df = load_and_clean_data("data/sales.csv")

    db_df = get_sales_data()

    if db_df.empty:
        save_sales_data(csv_df)

    df = get_sales_data()

except FileNotFoundError:

    st.error("Sales dataset not found. Check your data folder.")
    st.stop()

except Exception as e:

    st.error(f"Something went wrong: {e}")
    st.stop()


if df.empty:

    st.warning("No sales records available.")
    st.stop()


# -------------------------
# SIDEBAR FILTERS
# -------------------------

st.sidebar.header("Filter Sales Data")

regions = ["All"] + sorted(
    df["Region"].dropna().unique().tolist()
)

selected_region = st.sidebar.selectbox(
    "Select Region",
    regions
)

products = ["All"] + sorted(
    df["Product"].dropna().unique().tolist()
)

selected_product = st.sidebar.selectbox(
    "Select Product",
    products
)

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)


# -------------------------
# APPLY FILTERS
# -------------------------

filtered_df = df.copy()

if selected_region != "All":

    filtered_df = filtered_df[
        filtered_df["Region"] == selected_region
    ]

if selected_product != "All":

    filtered_df = filtered_df[
        filtered_df["Product"] == selected_product
    ]

if len(selected_dates) == 2:

    start_date, end_date = selected_dates

    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= start_date) &
        (filtered_df["Date"].dt.date <= end_date)
    ]

elif len(selected_dates) == 1:

    filtered_df = filtered_df[
        filtered_df["Date"].dt.date == selected_dates[0]
    ]


# -------------------------
# BUSINESS OVERVIEW
# -------------------------

st.subheader("Business Overview")

if filtered_df.empty:

    st.warning("No sales records found for the selected filters.")

else:

    summary = calculate_sales_summary(filtered_df)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        f"₹{summary['Total Revenue']:,.0f}"
    )

    col2.metric(
        "Total Orders",
        summary["Total Orders"]
    )

    col3.metric(
        "Items Sold",
        summary["Total Quantity"]
    )

    col4.metric(
        "Average Order Value",
        f"₹{summary['Average Order Value']:,.0f}"
    )


    # -------------------------
    # SALES CHARTS
    # -------------------------

    st.subheader("Sales by Category")

    category_data = sales_by_category(filtered_df)
    st.bar_chart(category_data)

    st.subheader("Sales by Region")

    region_data = sales_by_region(filtered_df)
    st.bar_chart(region_data)

    st.subheader("Monthly Sales")

    month_data = monthly_sales(filtered_df)
    st.bar_chart(month_data)


# -------------------------
# SALES RECORDS
# -------------------------

st.subheader("Filtered Sales Records")

st.dataframe(
    filtered_df,
    use_container_width=True
)


# -------------------------
# DOWNLOAD SALES REPORT
# -------------------------

st.subheader("Download Sales Report")

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download CSV Report",
    data=csv_data,
    file_name="sales_report.csv",
    mime="text/csv"
)


# -------------------------
# FOOTER
# -------------------------

st.caption("Developed using Python, Pandas and Streamlit")
