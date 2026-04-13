# Data Dictionary - Telco Customer Churn

## Dataset Overview

| Property | Value |
|----------|-------|
| File | `telco_churn.csv` |
| Source | [Kaggle: blastchar/telco-customer-churn](https://www.kaggle.com/blastchar/telco-customer-churn) |
| Rows | 7,043 |
| Columns | 21 |
| Target variable | `Churn` |
| Positive class | `Yes` (~26.5%) |

---

## Column Descriptions

### Identifier

| Column | Type | Description |
|--------|------|-------------|
| `customerID` | string | Unique customer identifier (e.g., `7590-VHVEG`) |

### Demographics

| Column | Type | Values | Description |
|--------|------|--------|-------------|
| `gender` | categorical | Male, Female | Customer gender |
| `SeniorCitizen` | binary | 0, 1 | Whether the customer is a senior citizen (65+) |
| `Partner` | categorical | Yes, No | Whether the customer has a partner |
| `Dependents` | categorical | Yes, No | Whether the customer has dependents |

### Services

| Column | Type | Values | Description |
|--------|------|--------|-------------|
| `PhoneService` | categorical | Yes, No | Whether the customer has phone service |
| `MultipleLines` | categorical | Yes, No, No phone service | Whether the customer has multiple phone lines |
| `InternetService` | categorical | DSL, Fiber optic, No | Type of internet service |
| `OnlineSecurity` | categorical | Yes, No, No internet service | Whether the customer has online security add-on |
| `OnlineBackup` | categorical | Yes, No, No internet service | Whether the customer has online backup add-on |
| `DeviceProtection` | categorical | Yes, No, No internet service | Whether the customer has device protection add-on |
| `TechSupport` | categorical | Yes, No, No internet service | Whether the customer has tech support add-on |
| `StreamingTV` | categorical | Yes, No, No internet service | Whether the customer has streaming TV add-on |
| `StreamingMovies` | categorical | Yes, No, No internet service | Whether the customer has streaming movies add-on |

### Account Information

| Column | Type | Values | Description |
|--------|------|--------|-------------|
| `Contract` | categorical | Month-to-month, One year, Two year | Contract term type |
| `PaperlessBilling` | categorical | Yes, No | Whether the customer uses paperless billing |
| `PaymentMethod` | categorical | Electronic check, Mailed check, Bank transfer (automatic), Credit card (automatic) | Payment method |
| `tenure` | numeric | 1-72 | Number of months the customer has been with the company |
| `MonthlyCharges` | numeric | 18.25-118.75 | Monthly charge amount in USD |
| `TotalCharges` | numeric | varies | Total amount charged over the customer lifetime in USD |

### Target

| Column | Type | Values | Description |
|--------|------|--------|-------------|
| `Churn` | binary | Yes, No | Whether the customer churned (cancelled service) |

---

## Key Relationships

- **Contract type** is the strongest predictor of churn. Month-to-month customers churn at 3-4x the rate of long-term contract holders.
- **Tenure** is inversely correlated with churn. New customers (< 12 months) are highest risk.
- **Fiber optic** internet customers churn more than DSL customers, likely due to higher costs and competitive alternatives.
- **Monthly charges** positively correlate with churn, especially for month-to-month customers.
- **Add-on services** (tech support, online security) are protective against churn.
