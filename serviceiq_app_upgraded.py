import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="ServiceIQ – Revenue Intelligence Dashboard", layout="wide")

# Initialize session state for transactions
if "transactions" not in st.session_state:
    st.session_state.transactions = pd.DataFrame(columns=["Date", "Type", "Amount", "Category"])

st.title("ServiceIQ – Revenue Intelligence Dashboard")

# Sidebar (everything remains intact)
st.sidebar.header("Dashboard Controls")
st.sidebar.markdown("Filter your data and download reports here.")

# Main Section: Monthly Data Input
st.subheader("Enter Monthly Data")
with st.form("monthly_data_form"):
    months = st.text_input("Months (comma separated)", "Jan, Feb, Mar")
    months_list = [m.strip() for m in months.split(",")]
    
    revenue = st.text_area("Revenue (₦)", "0,0,0")
    revenue_list = [float(r.replace(",","")) for r in revenue.split(",")]
    
    expenses = st.text_area("Expenses (₦)", "0,0,0")
    expenses_list = [float(e.replace(",","")) for e in expenses.split(",")]
    
    marketing = st.text_area("Marketing (₦)", "0,0,0")
    marketing_list = [float(mk.replace(",","")) for mk in marketing.split(",")]
    
    total_customers = st.text_area("Total Customers", "0,0,0")
    total_customers_list = [int(tc) for tc in total_customers.split(",")]
    
    returning_customers = st.text_area("Returning Customers", "0,0,0")
    returning_customers_list = [int(rc) for rc in returning_customers.split(",")]
    
    submitted = st.form_submit_button("Submit Monthly Data")

if submitted:
    # Create DataFrame
    df_monthly = pd.DataFrame({
        "Month": months_list,
        "Revenue": revenue_list,
        "Expenses": expenses_list,
        "Marketing": marketing_list,
        "Total Customers": total_customers_list,
        "Returning Customers": returning_customers_list
    })
    
    # Calculate KPIs
    df_monthly["Net Profit"] = df_monthly["Revenue"] - df_monthly["Expenses"]
    df_monthly["Profit Margin (%)"] = np.where(df_monthly["Revenue"] != 0,
                                               df_monthly["Net Profit"] / df_monthly["Revenue"] * 100, 0)
    df_monthly["Retention Rate (%)"] = np.where(df_monthly["Total Customers"] != 0,
                                                df_monthly["Returning Customers"] / df_monthly["Total Customers"] * 100, 0)
    df_monthly["Revenue per Customer (₦)"] = np.where(df_monthly["Total Customers"] != 0,
                                                     df_monthly["Revenue"] / df_monthly["Total Customers"], 0)
    df_monthly["Customer Acquisition Cost (₦)"] = np.where(df_monthly["Total Customers"] != 0,
                                                          df_monthly["Marketing"] / df_monthly["Total Customers"], 0)
    df_monthly["Marketing ROI (%)"] = np.where(df_monthly["Marketing"] != 0,
                                               (df_monthly["Revenue"] - df_monthly["Marketing"]) / df_monthly["Marketing"] * 100, 0)
    
    st.subheader("Monthly KPI Table")
    st.dataframe(df_monthly.style.format({
        "Revenue":"₦{:,.0f}",
        "Expenses":"₦{:,.0f}",
        "Marketing":"₦{:,.0f}",
        "Net Profit":"₦{:,.0f}",
        "Profit Margin (%)":"{:.2f}%",
        "Retention Rate (%)":"{:.2f}%",
        "Revenue per Customer (₦)":"₦{:,.2f}",
        "Customer Acquisition Cost (₦)":"₦{:,.2f}",
        "Marketing ROI (%)":"{:.2f}%"
    }))
    
    # Financial Trend Chart
    st.subheader("Financial Trend")
    st.line_chart(df_monthly.set_index("Month")[["Revenue","Expenses","Marketing","Net Profit"]])
    
    # Customer Trend Chart
    st.subheader("Customer Trend")
    st.line_chart(df_monthly.set_index("Month")[["Total Customers","Returning Customers"]])
    
    # Executive Insights
    st.subheader("Executive Insight")
    insight_msgs = []
    total_net = df_monthly["Net Profit"].sum()
    if total_net > 0:
        insight_msgs.append("✅ Overall net profit is positive. Good job!")
    else:
        insight_msgs.append("⚠️ Overall net profit is negative. Consider cost optimization.")
        
    avg_retention = df_monthly["Retention Rate (%)"].mean()
    if avg_retention > 50:
        insight_msgs.append("✅ Customer retention is strong.")
    else:
        insight_msgs.append("⚠️ Retention is below 50%. Consider loyalty programs.")
    
    avg_roi = df_monthly["Marketing ROI (%)"].mean()
    if avg_roi > 0:
        insight_msgs.append("✅ Marketing ROI is positive.")
    else:
        insight_msgs.append("⚠️ Marketing ROI is negative. Review campaigns.")
    
    for msg in insight_msgs:
        st.info(msg)
    
    # Download Report
    st.subheader("Download KPI Report")
    csv = df_monthly.to_csv(index=False).encode('utf-8')
    st.download_button("Download CSV", data=csv, file_name="ServiceIQ_KPI_Report.csv", mime="text/csv")

# --- Log Transaction Feature ---
st.subheader("Quick Transaction Log")
with st.expander("Log a Transaction (Revenue / Expense / Capital)"):
    with st.form("transaction_form"):
        trans_type = st.selectbox("Type", ["Revenue", "Expense", "Capital"])
        amount = st.number_input("Amount (₦)", min_value=0.0, step=100.0)
        category = st.text_input("Category (optional)")
        trans_submitted = st.form_submit_button("Add Transaction")
        
        if trans_submitted:
            new_trans = pd.DataFrame({
                "Date": [pd.Timestamp.now()],
                "Type": [trans_type],
                "Amount": [amount],
                "Category": [category]
            })
            st.session_state.transactions = pd.concat([st.session_state.transactions, new_trans], ignore_index=True)
            st.success(f"{trans_type} of ₦{amount} logged successfully!")

# Display logged transactions
if not st.session_state.transactions.empty:
    st.subheader("Logged Transactions")
    st.dataframe(st.session_state.transactions)
    
    # Download transactions
    trans_csv = st.session_state.transactions.to_csv(index=False).encode('utf-8')
    st.download_button("Download Transactions CSV", data=trans_csv, file_name="ServiceIQ_Transactions.csv", mime="text/csv")
