import pandas as pd
import json
import streamlit as st


# -----------------------------
# LOAD DATA
# -----------------------------
@st.cache_data
def load_data():

    transactions = pd.read_csv("data/transactions_data.csv")

    users = pd.read_csv("data/users_data.csv")

    cards = pd.read_csv("data/cards_data.csv")

    with open("data/mcc_codes.json", "r") as f:
        mcc = json.load(f)

    with open("data/train_fraud_labels.json", "r") as f:
        fraud = json.load(f)

    return transactions, users, cards, mcc, fraud


# -----------------------------
# CLEAN TRANSACTION DATA
# -----------------------------
def preprocess_transactions(df):

    df = df.copy()

    # Convert date
    df["date"] = pd.to_datetime(df["date"])

    # Amount Cleaning
    df["amount"] = (
        df["amount"]
        .astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
    )

    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    # Revenue column
    df["revenue"] = df["amount"].abs()

    # Transaction Type
    df["transaction_type"] = df["amount"].apply(
        lambda x: "Debit" if x < 0 else "Credit"
    )

    # Month
    df["Month"] = df["date"].dt.to_period("M").astype(str)

    # Year
    df["Year"] = df["date"].dt.year

    # Day
    df["Day"] = df["date"].dt.date

    return df


# -----------------------------
# DATA QUALITY
# -----------------------------
def data_quality(df):

    return {
        "Rows": len(df),
        "Columns": len(df.columns),
        "Duplicates": df.duplicated().sum(),
        "Missing Values": df.isna().sum().sum(),
    }


# -----------------------------
# KPIs
# -----------------------------
def total_revenue(df):
    return df["revenue"].sum()


def total_transactions(df):
    return len(df)


def average_transaction(df):
    return df["revenue"].mean()


def highest_transaction(df):
    return df["revenue"].max()


def lowest_transaction(df):
    return df["revenue"].min()


def total_customers(users):
    return users["id"].nunique()


def total_merchants(df):
    return df["merchant_id"].nunique()


def total_states(df):
    return df["merchant_state"].nunique()


def total_cities(df):
    return df["merchant_city"].nunique()


# -----------------------------
# TOP MERCHANTS
# -----------------------------
def top_merchants(df):

    return (
        df.groupby("merchant_id")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )


# -----------------------------
# REVENUE TREND
# -----------------------------
def revenue_trend(df):

    return (
        df.groupby("Month")["revenue"]
        .sum()
        .reset_index()
    )


# -----------------------------
# STATE REVENUE
# -----------------------------
def revenue_by_state(df):

    return (
        df.groupby("merchant_state")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(15)
    )


# -----------------------------
# CITY REVENUE
# -----------------------------
def revenue_by_city(df):

    return (
        df.groupby("merchant_city")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(15)
    )


# -----------------------------
# PAYMENT METHOD
# -----------------------------
def payment_method(df):

    return df["use_chip"].value_counts()


# -----------------------------
# ERROR ANALYSIS
# -----------------------------
def errors(df):

    return df["errors"].fillna("No Error").value_counts()

# -------------------------------------------------
# TOP CUSTOMERS
# -------------------------------------------------

def top_customers(df):

    return (
        df.groupby("client_id")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )


# -------------------------------------------------
# DAILY REVENUE
# -------------------------------------------------

def daily_revenue(df):

    return (
        df.groupby("Day")["revenue"]
        .sum()
        .reset_index()
    )


# -------------------------------------------------
# MONTHLY GROWTH
# -------------------------------------------------

def monthly_growth(df):

    growth = (
        df.groupby("Month")["revenue"]
        .sum()
        .reset_index()
    )

    growth["Growth %"] = (
        growth["revenue"]
        .pct_change()
        *100
    )

    return growth


# -------------------------------------------------
# MERCHANT CATEGORY
# -------------------------------------------------

def merchant_category(df, mcc):

    temp = df.copy()

    temp["Category"] = temp["mcc"].astype(str).map(mcc)

    return (
        temp.groupby("Category")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(15)
    )


# -------------------------------------------------
# TRANSACTION TYPE
# -------------------------------------------------

def transaction_type(df):

    return df["transaction_type"].value_counts()