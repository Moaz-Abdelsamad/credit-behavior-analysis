"""
Data cleaning and preprocessing for the Home Credit Default Risk datasets.

IMPORTANT - provenance
This file is a reconstruction. The original cleaning script was not kept when
the project was finished. Every step below is taken from the project's own
Data Cleaning Report (reports/Data-Cleaning-Report.pdf), which documented each
transformation per table. The logic and column lists follow that report; the
code itself was rewritten afterwards.

Datasets are not included in this repository. Download them from Kaggle:
https://www.kaggle.com/competitions/home-credit-default-risk/data

Expected input files (CSV) in DATA_DIR:
    application_train.csv, bureau.csv, bureau_balance.csv,
    credit_card_balance.csv, installments_payments.csv,
    POS_CASH_balance.csv, previous_application.csv

Run:  python cleaning.py
Output: one *_clean.csv per input file in OUTPUT_DIR.
"""

import os

import numpy as np
import pandas as pd

DATA_DIR = "data"
OUTPUT_DIR = "data/clean"

# ---------------------------------------------------------------- helpers

# Building / property features: averages, modes and medians of the apartment
# attributes. Dropped as a block in the report ("property-related averages").
PROPERTY_PREFIXES = (
    "APARTMENTS_", "BASEMENTAREA_", "COMMONAREA_", "ELEVATORS_",
    "ENTRANCES_", "FLOORSMAX_", "FLOORSMIN_", "LANDAREA_",
    "LIVINGAPARTMENTS_", "LIVINGAREA_", "NONLIVINGAPARTMENTS_",
    "NONLIVINGAREA_", "YEARS_BEGINEXPLUATATION_", "YEARS_BUILD_",
)

# Social circle counts, and how many times the client asked a credit bureau
# for their own data. Both dropped in the report.
SOCIAL_AND_BUREAU_COLS = [
    "OBS_30_CNT_SOCIAL_CIRCLE",
    "DEF_30_CNT_SOCIAL_CIRCLE",
    "OBS_60_CNT_SOCIAL_CIRCLE",
    "DEF_60_CNT_SOCIAL_CIRCLE",
    "AMT_REQ_CREDIT_BUREAU_HOUR",
    "AMT_REQ_CREDIT_BUREAU_DAY",
    "AMT_REQ_CREDIT_BUREAU_WEEK",
    "AMT_REQ_CREDIT_BUREAU_MON",
    "AMT_REQ_CREDIT_BUREAU_QRT",
    "AMT_REQ_CREDIT_BUREAU_YEAR",
]


def load(name):
    path = os.path.join(DATA_DIR, name)
    print(f"reading {path}")
    return pd.read_csv(path)


def save(df, name):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, name)
    df.to_csv(path, index=False)
    print(f"wrote {path}  shape={df.shape}")


def to_string_columns(df):
    """Cast every object column to pandas string dtype."""
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype("string")
    return df


# ---------------------------------------------------------------- 1. application_train

def clean_application_train():
    df = load("application_train.csv")
    print(f"  rows={len(df)}  cols={df.shape[1]}")

    # Drop the building-attribute block and the social / bureau-request counts.
    property_cols = [c for c in df.columns if c.startswith(PROPERTY_PREFIXES)]
    drop_cols = property_cols + [c for c in SOCIAL_AND_BUREAU_COLS if c in df.columns]
    df = df.drop(columns=drop_cols)
    print(f"  dropped {len(drop_cols)} columns")

    # Fill the gaps that mattered for the analysis.
    for col in ["AMT_ANNUITY", "AMT_GOODS_PRICE"]:
        df[col] = df[col].fillna(df[col].median())
    for col in ["NAME_TYPE_SUITE", "OCCUPATION_TYPE"]:
        df[col] = df[col].fillna("Unknown")
    df["CNT_FAM_MEMBERS"] = df["CNT_FAM_MEMBERS"].fillna(df["CNT_FAM_MEMBERS"].median())
    df["OWN_CAR_AGE"] = df["OWN_CAR_AGE"].fillna(0)

    # Engineered features.
    df["AGE"] = (-df["DAYS_BIRTH"] / 365.25).round(1)
    # 365243 is the sentinel for "not employed" in this dataset.
    days_employed = df["DAYS_EMPLOYED"].replace(365243, np.nan)
    df["YEARS_EMPLOYED"] = (-days_employed / 365.25).round(1)

    df = to_string_columns(df)
    save(df, "application_train_clean.csv")


# ---------------------------------------------------------------- 2. bureau

def clean_bureau():
    df = load("bureau.csv")
    print(f"  rows={len(df)}  cols={df.shape[1]}")

    # Keep a copy of the date and money columns for the model.
    copy_cols = [
        "DAYS_CREDIT", "CREDIT_DAY_OVERDUE", "DAYS_CREDIT_ENDDATE",
        "DAYS_ENDDATE_FACT", "AMT_CREDIT_MAX_OVERDUE", "AMT_CREDIT_SUM",
        "AMT_CREDIT_SUM_DEBT", "AMT_CREDIT_SUM_LIMIT",
        "AMT_CREDIT_SUM_OVERDUE", "AMT_ANNUITY",
    ]
    for col in copy_cols:
        if col in df.columns:
            df[f"{col}_NEW"] = df[col]

    # Active loan flag.
    df["IS_ACTIVE_LOAN"] = np.where(df["CREDIT_ACTIVE"] == "Active", 1, 0)

    df = to_string_columns(df)
    save(df, "bureau_clean.csv")


# ---------------------------------------------------------------- 3. bureau_balance

def clean_bureau_balance():
    df = load("bureau_balance.csv")
    print(f"  rows={len(df)}  cols={df.shape[1]}")
    # Inspected only; no material changes in the original work.
    print(f"  missing values: {int(df.isna().sum().sum())}")
    save(df, "bureau_balance_clean.csv")


# ---------------------------------------------------------------- 4. credit_card_balance

def clean_credit_card_balance():
    df = load("credit_card_balance.csv")
    print(f"  rows={len(df)}  cols={df.shape[1]}")

    # Money and count columns: a missing value means nothing happened.
    fill_zero = [c for c in df.columns if c.startswith(("AMT_", "CNT_", "SK_DPD"))]
    for col in fill_zero:
        df[col] = df[col].fillna(0)

    df["NAME_CONTRACT_STATUS"] = df["NAME_CONTRACT_STATUS"].astype("string")
    df = to_string_columns(df)
    save(df, "credit_card_balance_clean.csv")


# ---------------------------------------------------------------- 5. installments_payments

def clean_installments_payments():
    df = load("installments_payments.csv")
    print(f"  rows={len(df)}  cols={df.shape[1]}")

    df["AMT_PAYMENT"] = df["AMT_PAYMENT"].fillna(0)
    df["DAYS_ENTRY_PAYMENT"] = df["DAYS_ENTRY_PAYMENT"].fillna(df["DAYS_INSTALMENT"])

    # A payment is late when it was received after the instalment was due.
    df["PAY_STATUS"] = np.where(
        df["DAYS_ENTRY_PAYMENT"] > df["DAYS_INSTALMENT"], "Late", "On time"
    )

    df = to_string_columns(df)
    save(df, "installments_payments_clean.csv")


# ---------------------------------------------------------------- 6. POS_CASH_balance

def clean_pos_cash_balance():
    df = load("POS_CASH_balance.csv")
    print(f"  rows={len(df)}  cols={df.shape[1]}")

    for col in ["CNT_INSTALMENT", "CNT_INSTALMENT_FUTURE"]:
        df[col] = df[col].fillna(0)

    df["NAME_CONTRACT_STATUS"] = df["NAME_CONTRACT_STATUS"].astype("string")
    df = to_string_columns(df)
    save(df, "POS_CASH_balance_clean.csv")


# ---------------------------------------------------------------- 7. previous_application

def clean_previous_application():
    df = load("previous_application.csv")
    print(f"  rows={len(df)}  cols={df.shape[1]}")

    for col in ["AMT_ANNUITY", "AMT_DOWN_PAYMENT", "AMT_GOODS_PRICE"]:
        df[col] = df[col].fillna(df[col].median())
    for col in ["CNT_PAYMENT", "RATE_DOWN_PAYMENT"]:
        df[col] = df[col].fillna(0)

    df = to_string_columns(df)
    save(df, "previous_application_clean.csv")


# ---------------------------------------------------------------- main

STEPS = [
    clean_application_train,
    clean_bureau,
    clean_bureau_balance,
    clean_credit_card_balance,
    clean_installments_payments,
    clean_pos_cash_balance,
    clean_previous_application,
]

if __name__ == "__main__":
    for step in STEPS:
        print(f"\n=== {step.__name__} ===")
        step()
    print("\nDone.")
