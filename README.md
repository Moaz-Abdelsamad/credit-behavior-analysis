# Customer Credit Behavior Analysis

![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-pandas-3776AB?logo=python&logoColor=white)
![DAX](https://img.shields.io/badge/DAX-Measures-217346)
![NTI](https://img.shields.io/badge/NTI-Graduation%20Project-1f6feb)

Why do some clients repay their loans on time while others fall behind? This project cleans seven linked credit datasets, models them in Power BI, and looks for the behavioural signals that separate the two groups.

---

## Overview

The project was the graduation project for the **NTI (National Telecommunication Institute)** data analysis course, supervised by Eng. Huda Hemdan.

The business question: a lender wants to know why defaults happen, and which customer characteristics actually predict them. The analysis works through demographics, housing, employment, loan size and payment history, and finds that **behaviour beats financials**: income, loan amount and loan-to-income ratio look almost identical between defaulters and non-defaulters, while late payment history, marital status and occupation type separate them clearly.

## The data

[Home Credit Default Risk](https://www.kaggle.com/competitions/home-credit-default-risk/data) on Kaggle. Seven tables, linked by customer and previous-application keys.

| Table | Rows | Columns | What it holds |
|---|---:|---:|---|
| `application_train` | 307,511 | 122 | Client profile, loan and income, the `TARGET` default flag |
| `bureau` | 1,716,428 | 25 | The client's credit history at other institutions |
| `bureau_balance` | 27,299,925 | 3 | Monthly status of each bureau credit |
| `previous_application` | 1,670,214 | 37 | Earlier loan applications at Home Credit |
| `installments_payments` | 13,605,401 | 9 | Repayment records for previous loans |
| `POS_CASH_balance` | 10,001,358 | 8 | Monthly POS and cash loan balance |
| `credit_card_balance` | 3,840,312 | 23 | Monthly credit card balance |

The raw data is **not** included in this repository. It is a Kaggle competition dataset, it is several gigabytes, and its terms do not allow redistribution. Download it from the link above and drop the CSVs into `data/`.

## Data cleaning

Done in Python with pandas, one script per table. The full per-table record is in [`reports/Data-Cleaning-Report.pdf`](reports/Data-Cleaning-Report.pdf), and the script is [`src/cleaning.py`](src/cleaning.py).

| Table | What was done |
|---|---|
| `application_train` | Dropped the 47 building-attribute columns, the social circle counts and the credit-bureau request counts. Filled `AMT_ANNUITY`, `AMT_GOODS_PRICE`, `NAME_TYPE_SUITE`, `OCCUPATION_TYPE`, `CNT_FAM_MEMBERS`, `OWN_CAR_AGE`. Added `AGE` and `YEARS_EMPLOYED`. |
| `bureau` | Duplicated the date and money columns with a `_NEW` suffix, added an `IS_ACTIVE_LOAN` flag. |
| `bureau_balance` | Inspected for missing values; no material changes. |
| `credit_card_balance` | Filled money and count columns with 0. |
| `installments_payments` | Filled `AMT_PAYMENT` and `DAYS_ENTRY_PAYMENT`, added a `PAY_STATUS` column (Late / On time). |
| `POS_CASH_balance` | Filled `CNT_INSTALMENT` and `CNT_INSTALMENT_FUTURE`. |
| `previous_application` | Filled the annuity, down-payment, goods-price, instalment-count and down-payment-rate columns. |

> **Note on the script.** The original cleaning code was not kept after the project finished. `src/cleaning.py` was rewritten from the Data Cleaning Report, which documented every step above. It is a faithful reconstruction of the documented logic, not the original file. The script is tested to run end to end on a synthetic fixture.

## Data model

`application_train_clean` is the fact table; everything else hangs off it or off `previous_application`.

```
application_train ──< bureau ──< bureau_balance
        │
        └──< previous_application ──< installments_payments
                                   ├──< POS_CASH_balance
                                   └──< credit_card_balance
```

Full relationship list and the DAX measures are in [`docs/data-model.md`](docs/data-model.md).

## Dashboard

Two pages, built in Power BI over the cleaned tables.

### Client and loan analysis

![Client and loan analysis](screenshots/01-demographics-and-defaults.jpg)

Total clients, average age, average credit amount, the defaulter split, and how income, education, housing and family status line up against late payments.

### Loans and payment behaviour

![Loans and payment behaviour](screenshots/02-loans-and-delays.jpg)

Average loans per client, loan duration, loan-to-income ratio, late payment averages, and the history of late payers compared with everyone else.

## Key findings

| Finding | Value |
|---|---|
| Total clients | 307,511 |
| Default rate | 8.07% |
| Average loan amount | 599,026 |
| Average client income | 168,000 |
| Average client age | 43 |
| Average loan duration | 1,621 days, about 4.4 years |

- **Financial metrics barely separate the two groups.** Average income is 165K for defaulters against 169K for non-defaulters, and the loan-to-income ratio sits at 49-50% for both.
- **Payment history is the strongest signal.** Clients with past delays are far more likely to default, and defaulters show a much higher average delay.
- **Stability correlates with repayment.** Older clients, married clients, and those in stable employment or owning their home repay more reliably. Younger clients aged 25-35 and those renting or living with parents show more delays.
- **Occupation matters more than income.** Pensioners and state servants have the lowest late-payment ratios; "Working" clients dominate the late counts largely because they are the biggest group.

## Repository structure

```
home-credit-credit-behavior/
├── README.md
├── presentation/
│   └── Customer-Credit-Behavior-Analysis.pdf   # the 43-slide deck
├── screenshots/                                # the two dashboard pages
├── reports/
│   ├── Data-Cleaning-Report.pdf
│   └── Project-Overview.pdf
├── src/
│   └── cleaning.py                             # rebuilt from the report
└── docs/
    └── data-model.md                           # relationships and DAX
```

## Reproducing it

```bash
# 1. download the seven CSVs from Kaggle into data/
# 2. install the two dependencies
pip install pandas numpy

# 3. run the cleaning step
python src/cleaning.py
```

The cleaned files land in `data/clean/` and are what the Power BI model reads. The `.pbix` file is not included, because it was not kept after the project was submitted; the screenshots above show the finished report.

## Team

Graduation project team: Hassan Abdul-razeq, Marwan Omran, Abdalrhman Mohamed, Moaz AbdelSamad.
Supervisor: Eng. Huda Hemdan.
