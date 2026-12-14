# Data model and measures

The Power BI model built on the cleaned tables, and the DAX measures that drive the dashboard.

## Relationships

`application_train_clean` is the fact table. Every other table is reached through it, or through `previous_application`.

| From | To | Key |
|---|---|---|
| `application_train_clean` | `bureau_clean` | `SK_ID_CURR` |
| `bureau_clean` | `bureau_balance` | `SK_ID_BUREAU` |
| `application_train_clean` | `previous_application` | `SK_ID_CURR` |
| `previous_application` | `installments_payments` | `SK_ID_PREV` |
| `previous_application` | `POS_CASH_balance` | `SK_ID_PREV` |
| `previous_application` | `credit_card_balance` | `SK_ID_PREV` |

All relationships are one-to-many, filtered from the one side down to the many side. Keeping a single filter direction is what keeps the measures below from double counting.

## Measures

| Measure | DAX | What it answers |
|---|---|---|
| Customer Count | `DISTINCTCOUNT(application_train_clean[SK_ID_CURR])` | How many unique clients are in view |
| Average Income | `AVERAGE(application_train_clean[AMT_INCOME_TOTAL])` | Mean client income |
| Default Rate | `DIVIDE(COUNTROWS(FILTER(application_train_clean, application_train_clean[TARGET] = 1)), COUNTROWS(application_train_clean))` | Share of clients who defaulted |
| Late Payment Ratio | `DIVIDE(COUNTROWS(FILTER(installments_payments, installments_payments[DAYS_ENTRY_PAYMENT] > installments_payments[DAYS_INSTALMENT])), COUNTROWS(installments_payments))` | Share of instalments paid after the due date |
| Avg Loans per Customer | `DIVIDE(COUNTROWS(bureau_clean), DISTINCTCOUNT(bureau_clean[SK_ID_CURR]))` | How many external credits the average client holds |

## Why this model

- It allows one customer to be followed across their application, their external credit history, their previous applications at Home Credit, and every instalment they ever paid.
- Filtering a single client propagates through the whole chain, so a page-level slicer on the client works on every visual at once.
- One-to-many, single-direction relationships keep the row counts honest, which matters here: `bureau_balance` alone has 27 million rows and any accidental many-to-many will inflate every total.
