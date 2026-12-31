# DataVision AI

**Smarter Data, Sharper Decisions.**

DataVision AI is a web app that turns raw retail sales files into clean data, interactive charts, customer groups and sales forecasts.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-Cloud-3FCF8E?logo=supabase&logoColor=white)

## Table of Contents

1. [Project Overview and Problem Statement](#1-project-overview-and-problem-statement)
2. [Key Features](#2-key-features)
3. [Tech Stack](#3-tech-stack)
4. [System Architecture](#4-system-architecture)
5. [Authentication and API Flow](#5-authentication-and-api-flow)
6. [Database Schema](#6-database-schema)
7. [Machine Learning Pipeline](#7-machine-learning-pipeline)
8. [Project Folder Structure](#8-project-folder-structure)
9. [Environment Variables](#9-environment-variables)
10. [Local Setup on Windows](#10-local-setup-on-windows)
11. [Deployment Guide](#11-deployment-guide)
12. [Testing](#12-testing)
13. [Troubleshooting Guide](#13-troubleshooting-guide)
14. [Known Limitations](#14-known-limitations)
15. [Authors](#15-authors)

## 1. Project Overview and Problem Statement

**The problem.** Small and medium retail businesses collect sales records every day, but many cannot use them well:

- Sales files contain duplicates, cancelled orders, returns and missing dates.
- Analysis tools often need technical skills or a data analyst.
- Owners find it hard to see which customers matter most or how much stock they will need.

**The solution.** DataVision AI brings the whole process into one app. A user uploads a sales file, reviews and applies the cleaning, and then explores the results without writing any code.

**Objectives**

1. Clean retail sales data in a clear, repeatable way.
2. Show sales performance through interactive charts and reports.
3. Forecast daily sales by comparing two machine learning models.
4. Group customers by their buying behaviour.
5. Keep each user's account, profile and files in the cloud.

## 2. Key Features

| Feature | What it does | Main code |
|---|---|---|
| Accounts | Register, sign in, sign out and reset a password | `backend/authentication.py` |
| Dashboard | Shows total records, revenue, customers and date range, with light and dark modes | `frontend/pages/dashboard.py` |
| Data upload | Reads CSV, TSV, TXT, DATA, GZ and Excel files | `frontend/pages/data_upload.py` |
| Data cleaning | Removes duplicates and separates cancelled, returned, invalid and undated records | `frontend/pages/data_cleaning.py` |
| Sales analytics | Shows KPIs, trends, products, markets, customers and transactions | `frontend/pages/sales_analytics.py` |
| Sales forecasting | Predicts sales for the next 7, 30 or 90 days | `frontend/pages/sales_forecasting.py` |
| Customer segmentation | Scores customers with RFM and groups them with K-Means | `frontend/pages/customer_segmentation.py` |
| Business insights | Shows revenue trends and the top products, customers and markets | `frontend/pages/business_insights.py` |
| Reports | Downloads an executive PDF and CSV files | `frontend/pages/sales_analytics.py` |
| Saved work | Restores the user's original and cleaned files at the next login | `restore_user_dataset()` |
| Feedback | Saves a 1 to 5 star rating and an optional comment | `database/feedback_queries.py` |

## 3. Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Language | Python 3.13 | All application code |
| Web interface | Streamlit | Pages, forms, navigation and session state |
| Data processing | pandas, NumPy | Reading, cleaning and summarising data |
| Machine learning | scikit-learn | Random Forest, Gradient Boosting, K-Means and `StandardScaler` |
| Charts | Plotly | Interactive charts |
| Excel files | openpyxl, python-calamine, xlrd, pyxlsb | Reading Excel files |
| PDF reports | ReportLab | Building the executive PDF |
| Accounts | Supabase Auth | Sign-up, sign-in and password reset |
| Database | Supabase PostgreSQL | User profiles and feedback |
| File storage | Supabase Storage | Original and cleaned datasets |
| Settings | python-dotenv, Streamlit secrets | Loading private settings |
| Testing | pytest, unittest | 64 automated tests |

## 4. System Architecture

The app is a single Streamlit program. Pages call Python functions directly, and those functions talk to Supabase over HTTPS.

```mermaid
%%{init: {"flowchart": {"subGraphTitleMargin": {"top": 6, "bottom": 18}}}}%%
flowchart TB
    USER(["User<br/>Web browser"])

    subgraph FE["STREAMLIT FRONTEND"]
        APP["app.py<br/>main() chooses the page"]
        LOGIN["login.py<br/>register.py"]
        DASH["dashboard.py"]
        UPLOAD["data_upload.py"]
        CLEANPAGE["data_cleaning.py"]
        FORECASTPAGE["sales_forecasting.py"]
        SEGPAGE["customer_segmentation.py"]
        REPORTS["sales_analytics.py<br/>business_insights.py"]
    end

    subgraph BE["BACKEND AND ML LAYER"]
        AUTH["authentication.py<br/>Accounts, sessions,<br/>saved datasets"]
        FEEDBACK["feedback_queries.py<br/>insert_feedback()"]
        CLEAN["Data cleaning<br/>_prepare_cleaning()"]
        FEATURES["forecasting.py<br/>Daily sales and features"]
        TRAIN["model_training.py<br/>Trains and compares"]
        RF["Random Forest"]
        GB["Gradient Boosting"]
        KM["customer_clustering.py<br/>RFM and K-Means"]
        CLIENT["supabase_client.py<br/>get_supabase()"]
    end

    subgraph SB["SUPABASE CLOUD"]
        SAUTH["Supabase Auth<br/>auth.users"]
        DB[("PostgreSQL<br/>profiles, feedback")]
        STORE[("Storage bucket<br/>user-datasets")]
    end

    USER <-->|"HTTPS"| APP
    APP -->|"public"| LOGIN
    APP -->|"login required"| DASH
    DASH --> UPLOAD & CLEANPAGE & FORECASTPAGE & SEGPAGE & REPORTS

    LOGIN --> AUTH
    DASH -->|"log out"| AUTH
    DASH --> FEEDBACK
    UPLOAD -->|"original file"| CLIENT
    CLEANPAGE --> CLEAN
    CLEAN -->|"clean rows"| AUTH
    FORECASTPAGE --> FEATURES --> TRAIN
    TRAIN --> RF & GB
    SEGPAGE --> KM

    AUTH --> CLIENT
    FEEDBACK --> CLIENT
    CLIENT --> SAUTH & DB & STORE

    classDef user fill:#FFE8C7,stroke:#D97706,color:#17152F
    classDef front fill:#E9DFFF,stroke:#713BDB,color:#17152F
    classDef back fill:#FFE0EC,stroke:#F04491,color:#17152F
    classDef cloud fill:#D5F5F0,stroke:#18B8A6,color:#17152F
    class USER user
    class APP,LOGIN,DASH,UPLOAD,CLEANPAGE,FORECASTPAGE,SEGPAGE,REPORTS front
    class AUTH,FEEDBACK,CLEAN,FEATURES,TRAIN,RF,GB,KM,CLIENT back
    class SAUTH,DB,STORE cloud
```

`_prepare_cleaning()` is backend logic, but its code is in `frontend/pages/data_cleaning.py`.

**How a request moves through the system**

1. The user opens a page or clicks a button in the browser.
2. Streamlit reruns `app.py`, and `main()` shows the current page.
3. The page calls a backend, database or machine learning function.
4. Functions that need saved data reach Supabase through `get_supabase()`.
5. The page shows the result as cards, charts, tables or downloads.

### Key modules and responsibilities

| Module | Responsibility | Main functions |
|---|---|---|
| `app.py` | Starts the app, checks the login and opens the right page | `main()`, `_require_login()` |
| `backend/authentication.py` | Accounts, sessions, profiles and saved datasets | `register_user()`, `login_user()`, `logout_user()` |
| `backend/forecasting.py` | Daily sales totals and forecasting features | `prepare_daily_sales()`, `create_forecasting_features()` |
| `backend/dates.py` | Reads dates the same way on every page | `parse_dates()` |
| `database/supabase_client.py` | Checks the settings and connects to Supabase | `get_supabase()` |
| `database/connection_errors.py` | Plain messages for connection problems | `connection_message()` |
| `database/feedback_queries.py` | Saves user feedback | `insert_feedback()` |
| `models/random_forest.py` | Random Forest settings | `create_random_forest()` |
| `models/gradient_boosting.py` | Gradient Boosting settings | `create_gradient_boosting()` |
| `models/model_training.py` | Trains, compares and selects the forecasting model | `train_and_evaluate_models()` |
| `models/customer_clustering.py` | RFM scores and K-Means groups | `add_rfm_scores()`, `cluster_customers()` |
| `frontend/pages/` | One file per page | `show_dashboard_page()` and others |
| `frontend/components/` | Shared layout, charts, caching and dataset handling | `apply_shell()`, `build_chart()`, `get_cleaned_dataset()` |

## 5. Authentication and API Flow

### 5.1 Complete sequence

```mermaid
sequenceDiagram
    autonumber
    actor U as User
    participant P as Streamlit<br/>pages
    participant B as authentication.py
    participant A as Supabase Auth
    participant D as PostgreSQL<br/>profiles
    participant S as Storage<br/>user-datasets

    Note over U,S: 1. REGISTER
    U->>P: Fill in account and business details
    P->>B: register_user(...)
    B->>A: POST /auth/v1/signup
    A-->>B: Account created
    alt Email confirmation is off
        B->>D: Upsert the profiles row
    else Email confirmation is on
        A-->>U: Email with a confirmation link
    end
    B-->>P: success = True
    P-->>U: Registration successful
    opt Email confirmation is on
        U->>A: Click the emailed link
        A-->>P: Return to /?confirmed=1
        P-->>U: Login page says the email is confirmed
    end

    Note over U,S: 2. LOGIN
    U->>P: Enter email and password
    P->>B: login_user(email, password)
    B->>A: POST /auth/v1/token?grant_type=password
    alt Wrong details or no connection
        A-->>B: Error
        B-->>P: success = False and a message
        P-->>U: Show the error
    else Correct details
        A-->>B: User and session (JWT)
        Note over B: Save user in st.session_state
        B->>D: fetch_user_profile(user_id)
        D-->>B: Profile row, created now if missing
        B->>S: restore_user_dataset(user_id)
        S-->>B: Original and cleaned files, if saved
        B-->>P: success = True
        P-->>U: Open the Dashboard
    end

    Note over U,S: 3. FORGOT PASSWORD
    U->>P: Enter email in Forgot password
    P->>B: request_password_reset(email)
    B->>A: POST /auth/v1/recover
    A-->>U: Email with a one-time reset link
    P-->>U: Same message whether or not the account exists

    Note over U,S: 4. RESET LINK AND NEW PASSWORD
    U->>P: Open /?token_hash=...&type=recovery
    Note over P: _reset_token() reads the token
    P-->>U: Show the Set a new password form
    U->>P: Enter the new password twice
    P->>B: complete_password_reset(token_hash, new_password)
    B->>A: POST /auth/v1/verify
    A-->>B: Temporary recovery session
    B->>A: PUT /auth/v1/user
    A-->>B: Password updated
    B->>A: POST /auth/v1/logout
    P-->>U: Return to Login with a success message

    Note over U,S: 5. SESSION CHECK ON EVERY PAGE RUN
    U->>P: Open a workspace page
    Note over P: _require_login() checks<br/>the user in st.session_state
    alt Signed in
        P-->>U: Show the page
    else Not signed in
        P-->>U: Send back to Login
    end

    Note over U,S: 6. LOGOUT
    U->>P: Click log out
    P->>B: logout_user()
    B->>A: POST /auth/v1/logout
    Note over B: Clear user and dataset session keys
    P-->>U: Show Login
```

### 5.2 Session handling

- Streamlit keeps each visitor's data in `st.session_state`. The main keys are `user`, `user_profile`, `page`, `uploaded_dataset` and `cleaned_sales_dataset`.
- Refreshing the browser starts a new session, so the user signs in again and their saved files are restored.
- Logging out clears the session but keeps the files saved in Supabase.

### 5.3 Function reference

| Function | File | Purpose |
|---|---|---|
| `init_auth_state()` | `backend/authentication.py` | Creates the `page`, `user` and `user_profile` session keys |
| `get_app_url()` | `backend/authentication.py` | Finds the address that email links should return to |
| `register_user()` | `backend/authentication.py` | Creates an account and its profile |
| `login_user()` | `backend/authentication.py` | Signs in, then loads the profile and saved files |
| `request_password_reset()` | `backend/authentication.py` | Sends the reset email |
| `complete_password_reset()` | `backend/authentication.py` | Checks the reset token and saves the new password |
| `logout_user()` | `backend/authentication.py` | Signs out and clears the session's data |
| `fetch_user_profile()` | `backend/authentication.py` | Reads one row from `profiles` |
| `save_cleaned_dataset()` | `backend/authentication.py` | Uploads the cleaned data, with up to three attempts |
| `restore_user_dataset()` | `backend/authentication.py` | Restores saved files once per login |
| `get_supabase()` | `database/supabase_client.py` | Returns the Supabase client |
| `connection_message()` | `database/connection_errors.py` | Turns connection errors into plain messages |
| `insert_feedback()` | `database/feedback_queries.py` | Adds one row to `feedback` |

### 5.4 Supabase API calls

The `supabase-py` library makes these calls for the app:

| Action | Method and path |
|---|---|
| Register | `POST /auth/v1/signup` |
| Login | `POST /auth/v1/token?grant_type=password` |
| Forgot password | `POST /auth/v1/recover` |
| Check a reset token | `POST /auth/v1/verify` |
| Save a new password | `PUT /auth/v1/user` |
| Logout | `POST /auth/v1/logout` |
| Read a profile | `GET /rest/v1/profiles` |
| Save a profile | `POST /rest/v1/profiles` |
| Send feedback | `POST /rest/v1/feedback` |
| List saved files | `POST /storage/v1/object/list/user-datasets` |
| Upload a file | `POST /storage/v1/object/user-datasets/{path}` |
| Download a file | `GET /storage/v1/object/user-datasets/{path}` |

## 6. Database Schema

```mermaid
erDiagram
    auth_users["auth.users"] {
        uuid id PK "Created by Supabase Auth"
        text email "Login email"
        jsonb raw_user_meta_data "Answers from Register"
    }

    profiles["public.profiles"] {
        uuid id PK, FK "Same value as auth.users.id"
        text full_name
        text business_name
        text business_type
        text industry
        text business_size
        text country
        text product_range
        text business_goal
        timestamptz created_at
    }

    feedback["public.feedback"] {
        bigint id PK "bigserial"
        text user_email "Copied email, not a foreign key"
        int rating "CHECK 1 to 5"
        text comment "Optional"
        timestamptz created_at "DEFAULT now()"
    }

    storage_objects["storage.objects"] {
        uuid id PK
        text bucket_id "user-datasets"
        text name "Path starts with the user id"
    }

    auth_users ||--o| profiles : "has one profile"
    auth_users ||--o{ storage_objects : "saves files in"
    auth_users |o..o{ feedback : "sends, matched by email only"
```

For `auth.users` and `storage.objects`, which Supabase manages, only the columns this app relies on are shown.

**Relationships**

| From | To | Cardinality | How they are linked |
|---|---|---|---|
| `auth.users.id` | `profiles.id` | One to zero or one | The app saves the user's Auth ID as the profile ID |
| `auth.users.id` | `storage.objects.name` | One to many | The first folder in the file path is the user's ID |
| `auth.users.email` | `feedback.user_email` | One to many, not enforced | Plain text copy, not a foreign key |

### Setup SQL

`database/schema.sql` is currently empty. To set up a **new** Supabase project, create a private Storage bucket named `user-datasets`, then run this in the SQL Editor. The tables and column types match the project. The `profiles` foreign key and all the security policies are recommended settings, so compare them with an existing database before changing it.

```sql
-- User profiles
create table if not exists public.profiles (
    id uuid primary key references auth.users (id) on delete cascade,
    full_name text,
    business_name text,
    business_type text,
    industry text,
    business_size text,
    country text,
    product_range text,
    business_goal text,
    created_at timestamptz default now()
);

-- User feedback
create table if not exists public.feedback (
    id bigserial primary key,
    user_email text,
    rating int check (rating between 1 and 5),
    comment text,
    created_at timestamptz default now()
);

-- Row Level Security
alter table public.profiles enable row level security;
alter table public.feedback enable row level security;

create policy "Users read their own profile"
    on public.profiles for select to authenticated
    using (id = auth.uid());

create policy "Users create their own profile"
    on public.profiles for insert to authenticated
    with check (id = auth.uid());

create policy "Users update their own profile"
    on public.profiles for update to authenticated
    using (id = auth.uid())
    with check (id = auth.uid());

create policy "Users send feedback"
    on public.feedback for insert to authenticated
    with check (user_email = auth.jwt() ->> 'email');

-- Each user can only reach their own Storage folder
create policy "Users manage their own datasets"
    on storage.objects for all to authenticated
    using (
        bucket_id = 'user-datasets'
        and (storage.foldername(name))[1] = auth.uid()::text
    )
    with check (
        bucket_id = 'user-datasets'
        and (storage.foldername(name))[1] = auth.uid()::text
    );
```

## 7. Machine Learning Pipeline

### 7.1 Complete pipeline

```mermaid
flowchart LR
    RAW["Raw sales file<br/>CSV or Excel"] --> LOAD["Load<br/>_load_file()"]

    subgraph PREP["CLEANING AND PREPROCESSING"]
        CLEAN["_prepare_cleaning()<br/>Removes duplicates,<br/>cancelled orders, returns,<br/>invalid, undated rows"]
        DATA[("Clean sales data")]
        CLEAN --> DATA
    end

    LOAD --> CLEAN

    subgraph FORECAST["SALES FORECASTING"]
        FEAT["Daily sales<br/>11 features"]
        RF["Random Forest"]
        GB["Gradient Boosting"]
        BEST{"Lowest<br/>MAE?"}
        PRED["create_forecast()<br/>7, 30 or 90 days"]
        FEAT --> RF --> BEST
        FEAT --> GB --> BEST
        BEST --> PRED
    end

    subgraph SEGMENT["CUSTOMER SEGMENTATION"]
        RFM["Customer totals<br/>RFM scores"]
        SCALE["log1p and<br/>StandardScaler"]
        KM["K-Means<br/>2 to 5 groups"]
        RFM --> SCALE --> KM
    end

    subgraph RESULTS["VISUALIZATIONS"]
        V1["Forecast line charts<br/>Accuracy table, CSV"]
        V2["Group bar, pie and<br/>scatter charts, CSV"]
        V3["Sales charts, KPIs,<br/>PDF and CSV reports"]
    end

    DATA --> FEAT
    DATA --> RFM
    DATA -->|"no ML"| V3
    PRED --> V1
    KM --> V2

    classDef input fill:#FFE8C7,stroke:#D97706,color:#17152F
    classDef prep fill:#E9DFFF,stroke:#713BDB,color:#17152F
    classDef model fill:#FFE0EC,stroke:#F04491,color:#17152F
    classDef result fill:#D5F5F0,stroke:#18B8A6,color:#17152F
    class RAW,LOAD input
    class CLEAN,DATA prep
    class FEAT,RF,GB,BEST,PRED,RFM,SCALE,KM model
    class V1,V2,V3 result
```

### 7.2 Data the app needs

Column names can vary. For example, `UnitPrice` and `Unit Price` are both accepted.

| Data | Example column | Needed for |
|---|---|---|
| Quantity | `Quantity` | Cleaning and all reports |
| Price | `UnitPrice` | Cleaning and all reports |
| Date | `InvoiceDate` | Sales analytics and forecasting |
| Customer | `CustomerID` | Customer segmentation |
| Order number | `InvoiceNo` | Finding cancelled orders, which start with `C` |
| Product | `Description` | Product rankings |
| Country | `Country` | Market rankings |

### 7.3 Cleaning rules

| Record type | Rule | Result |
|---|---|---|
| Duplicate | The whole row is repeated | Removed |
| Cancelled | The order number starts with `C` | Listed separately |
| Return | The quantity is below 0 | Listed separately |
| Invalid | The quantity is missing or 0, or the price is missing, 0 or below | Listed separately |
| Missing date | The date is empty or unreadable | Listed separately |
| Clean | Passes every check | Used in all reports |

### 7.4 Sales forecasting

1. `prepare_daily_sales()` removes cancelled and non-positive sales, totals sales per day and fills empty days with 0.
2. `create_forecasting_features()` creates 11 features:
   - Calendar: `day_of_week`, `day_of_month`, `month`, `quarter`, `day_of_year`, `is_weekend`
   - Sales history: `lag_1`, `lag_7`, `lag_14`, `rolling_mean_7`, `rolling_mean_14`
3. `train_and_evaluate_models()` trains both models on the oldest 80% of days and tests them on the newest 20%.
4. The results are compared with a Weekly Baseline, which repeats the sales from the same weekday last week.
5. The machine learning model with the lowest MAE is trained again on all the data.
6. `create_forecast()` predicts one day at a time and uses each prediction for the next day.

| Setting | Random Forest | Gradient Boosting |
|---|---|---|
| scikit-learn class | `RandomForestRegressor` | `GradientBoostingRegressor` |
| `n_estimators` | 200 | 200 |
| `max_depth` | 12 | 3 |
| `learning_rate` | Not used | 0.05 |
| `min_samples_split` | 5 | 5 |
| `min_samples_leaf` | 2 | 2 |
| `random_state` | 42 | 42 |

**How the models are measured**

| Metric | Meaning | Better when |
|---|---|---|
| MAE | Average size of the daily error | Lower |
| RMSE | Like MAE, but large errors count more | Lower |
| R² | How much of the ups and downs the model explains | Closer to 1 |

The split follows the calendar, so the models are always tested on days that come after their training data. This prevents future information from leaking into training.

The app needs at least **44 days** of sales history: the features look back 14 days, and training needs 30 usable days.

### 7.5 Customer segmentation

1. `prepare_customer_data()` creates one row per customer with recency, orders, spending and items.
2. `add_rfm_scores()` scores Recency, Frequency and Monetary value from 1 to 5.
3. `cluster_customers()` reduces very large values with `log1p`, scales the data with `StandardScaler` and groups customers with `KMeans`.
4. Each group gets a name, such as High-Value, At-Risk, Frequent or Occasional Customers.

The user chooses 2 to 5 groups, and the default is 4. K-Means only numbers the groups, so the app names them by comparing their average spending, order frequency and recency.

### 7.6 Charts and results

| Page | Charts and results |
|---|---|
| Sales Analytics | Monthly revenue (area), revenue by market (pie), top products (bar), daily sales (line) |
| Sales Forecasting | Real versus estimated sales (line), upcoming sales (line), accuracy table |
| Customer Segmentation | RFM scores (bar), average spending (bar), group sizes (bar), sales share (pie), orders versus spending (scatter) |
| Business Insights | Daily revenue (line), monthly revenue (bar), top products, customers and markets (bar) |

## 8. Project Folder Structure

Generated `__pycache__` folders are left out. Files marked *(empty)* are placeholders with no content yet.

```text
DataVision-AI/
|
|-- app.py                          Starts the app and chooses which page to show
|-- requirements.txt                Python packages to install
|-- README.md                       Project documentation
|-- .gitignore                      Keeps .env out of Git
|-- .env                            Private settings, created by you, never uploaded
|
|-- .streamlit/
|   `-- config.toml                 Streamlit theme colours
|
|-- backend/                        Accounts and data logic
|   |-- __init__.py                 Marks the folder as a Python package (empty)
|   |-- authentication.py           Accounts, sessions, profiles and saved datasets
|   |-- data_loader.py              Standalone file reader, not used by the pages yet
|   |-- data_validation.py          Dataset checks, currently used by the tests only
|   |-- dates.py                    Reads dates the same way on every page
|   |-- forecasting.py              Daily sales totals and forecasting features
|   `-- performance.py              Logs how long operations take
|
|-- database/                       Supabase access
|   |-- __init__.py                 Marks the folder as a Python package (empty)
|   |-- connection_errors.py        Plain messages for connection problems
|   |-- data_queries.py             Placeholder for dataset queries (empty)
|   |-- feedback_queries.py         Saves user feedback
|   |-- schema.sql                  Placeholder for the database SQL (empty)
|   |-- storage.py                  Placeholder for storage functions (empty)
|   |-- supabase_client.py          Checks the settings and creates the Supabase client
|   `-- user_queries.py             Profile queries, not used by the pages yet
|
|-- frontend/                       Everything the user sees
|   |-- __init__.py                 Marks the folder as a Python package (empty)
|   |-- components/                 Parts shared between pages
|   |   |-- __init__.py             Marks the folder as a Python package (empty)
|   |   |-- data_cache.py           Caching for data processing and CSV downloads
|   |   |-- dataset_session.py      Keeps every page on the same dataset
|   |   |-- shell.py                Shared page layout, top bar and headings
|   |   `-- ui.py                   Shared footer, logo, charts and styles
|   `-- pages/                      One file per page
|       |-- __init__.py             Marks the folder as a Python package (empty)
|       |-- business_insights.py    Revenue trends and top performers
|       |-- customer_segmentation.py  RFM scores and customer groups
|       |-- dashboard.py            Home page, navigation, KPIs and feedback
|       |-- data_cleaning.py        Cleaning review and cleaning rules
|       |-- data_upload.py          File upload and preview
|       |-- login.py                Sign in, forgot password and new password
|       |-- register.py             Account and business profile form
|       |-- sales_analytics.py      Sales charts, filters, PDF and CSV reports
|       `-- sales_forecasting.py    Forecasts and model comparison
|
|-- models/                         Machine learning
|   |-- __init__.py                 Marks the folder as a Python package (empty)
|   |-- customer_clustering.py      RFM scoring and K-Means groups
|   |-- gradient_boosting.py        Gradient Boosting settings
|   |-- model_training.py           Trains, compares and selects the models
|   `-- random_forest.py            Random Forest settings
|
|-- tests/                          Automated tests
|   |-- __init__.py                 Marks the folder as a Python package (empty)
|   |-- test_customer_clustering.py RFM and K-Means tests
|   |-- test_data_validation.py     Dataset check tests
|   |-- test_database.py            Live Supabase connection test
|   |-- test_dates.py               Date reading tests
|   |-- test_forecasting.py         Random Forest tests
|   |-- test_gradient_boosting.py   Gradient Boosting tests
|   |-- test_model_training.py      Model training and comparison tests
|   `-- test_preprocessing.py       Data cleaning tests
|
|-- config/
|   |-- __init__.py                 Marks the folder as a Python package (empty)
|   `-- settings.py                 Placeholder for app settings (empty)
|
|-- assets/
|   `-- styles/                     Placeholder stylesheets, styles are in the Python files
|       |-- analytics.css           Analytics styles (empty)
|       |-- auth.css                Login and Register styles (empty)
|       |-- components.css          Component styles (empty)
|       |-- dashboard.css           Dashboard styles (empty)
|       |-- main.css                Global styles (empty)
|       `-- sidebar.css             Sidebar styles (empty)
|
|-- images/                         Placeholder images, the app draws its logo as SVG
|   |-- dashboard_illustration.png  Dashboard picture (empty)
|   |-- login_illustration.png      Login picture (empty)
|   `-- logo.png                    Logo picture (empty)
|
`-- data/                           Local data folders, not used by the app yet
    |-- processed/
    |   `-- .gitkeep                Keeps the empty folder in Git
    |-- raw/
    |   `-- .gitkeep                Keeps the empty folder in Git
    `-- uploads/
        `-- .gitkeep                Keeps the empty folder in Git
```

## 9. Environment Variables

| Variable | Required | Purpose | Example |
|---|---|---|---|
| `SUPABASE_URL` | Yes | Address of the Supabase project | `https://your-project-ref.supabase.co` |
| `SUPABASE_KEY` | Yes | Publishable or `anon` key | `your-publishable-or-anon-key` |
| `APP_URL` | When deployed | Address that email links return to | `https://your-app.onrender.com` |

Find the first two in your Supabase project's API settings.

**On your computer**, put them in a file named `.env` in the project folder:

```env
SUPABASE_URL=https://your-project-ref.supabase.co
SUPABASE_KEY=your-publishable-or-anon-key
APP_URL=http://localhost:8501
```

**On Render**, add them as environment variables.

**On Streamlit Community Cloud**, add them under the app's Secrets:

```toml
SUPABASE_URL = "https://your-project-ref.supabase.co"
SUPABASE_KEY = "your-publishable-or-anon-key"
APP_URL = "https://your-app.streamlit.app"
```

If a value is set in both places, Streamlit secrets are used before environment variables.

> **Keep these private.** Never upload real values to GitHub, and never use the Supabase `service_role` or secret key in this app. If you create `.streamlit/secrets.toml` on your computer, add it to `.gitignore` first, because only `.env` is ignored now.

## 10. Local Setup on Windows

You need Python 3.13, Git and a Supabase project prepared as described in [Database Schema](#6-database-schema). Run these in PowerShell:

| Step | Command |
|---|---|
| 1. Download the project | `git clone https://github.com/eshaal22/DataVision-AI.git` |
| 2. Open its folder | `cd DataVision-AI` |
| 3. Create a virtual environment | `py -3.13 -m venv .venv` |
| 4. Activate it in PowerShell | `.\.venv\Scripts\Activate.ps1` |
| 4. Or activate it in CMD | `.venv\Scripts\activate.bat` |
| 5. Install the packages | `python -m pip install -r requirements.txt` |
| 6. Create `.env` and add your [settings](#9-environment-variables) | `notepad .env` |
| 7. Start the app | `python -m streamlit run app.py` |

Open `http://localhost:8501`. Press `Ctrl + C` in the terminal to stop the app.

If PowerShell blocks step 4, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first. It only affects the current window.

## 11. Deployment Guide

### 11.1 Create the Render service

Push the project to GitHub. In Render, create a new **Web Service**, connect the repository and enter these settings:

| Setting | Value |
|---|---|
| Language | Python 3 |
| Branch | `main` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `streamlit run app.py --server.port $PORT --server.address 0.0.0.0` |
| Health Check Path | `/_stcore/health` |
| `PYTHON_VERSION` | `3.13.7` |
| `SUPABASE_URL` | Your Supabase project address |
| `SUPABASE_KEY` | Your publishable or `anon` key |
| `APP_URL` | Your Render address, without a slash at the end |

### 11.2 Configure Supabase redirects

In Supabase, open **Authentication**, then **URL Configuration**:

| Setting | Value |
|---|---|
| Site URL | `https://your-app.onrender.com` |
| Redirect URLs | `https://your-app.onrender.com/**` |
| Redirect URLs, for local testing | `http://localhost:8501/**` |

Add the exact `https://your-app.onrender.com` address to the Redirect URLs too, because password reset links use it without a path.

### 11.3 Update the reset email

In Supabase, open the **Reset Password** email template and use this link. The new password form does not open without it.

```html
<a href="{{ .RedirectTo }}/?token_hash={{ .TokenHash }}&type=recovery">Reset password</a>
```

### 11.4 Check the live app

- [ ] The Login page opens at the Render address.
- [ ] A new user can register and confirm their email.
- [ ] The confirmation link returns to the live app, not `localhost`.
- [ ] A password reset works from the email to the new login.
- [ ] A file can be uploaded and cleaned, and is restored after signing in again.
- [ ] The executive PDF downloads.

## 12. Testing

Install pytest and run all the tests:

```powershell
python -m pip install pytest
python -m pytest -q
```

| Test file | Tests | Covers |
|---|---|---|
| `test_customer_clustering.py` | 11 | Customer totals, RFM scores and K-Means |
| `test_data_validation.py` | 7 | Required columns and data quality checks |
| `test_database.py` | 1 | Live connection to `profiles` |
| `test_dates.py` | 13 | Date formats, order and time zones |
| `test_forecasting.py` | 5 | Random Forest model |
| `test_gradient_boosting.py` | 5 | Gradient Boosting model |
| `test_model_training.py` | 14 | Training, metrics and model selection |
| `test_preprocessing.py` | 8 | Cleaning rules |
| **Total** | **64** | |

`test_database.py` needs an internet connection and valid Supabase settings.

## 13. Troubleshooting Guide

| Problem | Likely cause | What to do |
|---|---|---|
| "The Supabase settings are missing" | `SUPABASE_URL` or `SUPABASE_KEY` is not set | Check `.env` on your computer, or the variables on your host, then restart the app |
| "The Supabase address is not valid" | `SUPABASE_URL` has a typing mistake | Use `https://your-project-ref.supabase.co` |
| `[Errno 11001] getaddrinfo failed`, or "We could not reach the server" | The computer could not find the Supabase address | Check the internet connection, VPN and `SUPABASE_URL`. Also check that the Supabase project is not paused |
| Email links open `localhost` | The Site URL, Redirect URLs or `APP_URL` are not set for the live app | Follow [Configure Supabase redirects](#112-configure-supabase-redirects), then request a new email. Old emails keep the old link |
| The reset link opens the normal Login page | The email template does not use `token_hash` | Follow [Update the reset email](#113-update-the-reset-email) |
| "This reset link has expired or was already used" | Each link works once and for a limited time | Request a new reset email |
| "Too many reset requests" | The Supabase email limit was reached | Wait and try again. For real use, set up custom SMTP in Supabase |
| No email arrives | It is in spam, or Supabase's built-in email service will not send to that address | Check spam. Set up custom SMTP to send to people outside your Supabase project team |
| "Email not confirmed" | The user has not clicked the confirmation link | Open the confirmation email first |
| Feedback or files do not save | Security policies are missing | Check the policies in [Setup SQL](#setup-sql) and the `user-datasets` bucket |
| "Could not create PDF" | `reportlab` is not installed | Run `python -m pip install -r requirements.txt` again |
| "Only N calendar days are available", or "At least 30 usable training records are required" | The sales history is too short to forecast | Use a file covering at least 44 days |
| `ModuleNotFoundError` | The packages or virtual environment are missing | Activate `.venv` and install the packages again |
| Port 8501 is already in use | Another Streamlit app is running | Run `python -m streamlit run app.py --server.port 8502` |

## 14. Known Limitations

- **Shared Supabase client:** all visitors to one running app share the same Supabase client, so the most recent sign-in is used for database and storage requests. The app needs one client per user before several people can safely use it at the same time.
- **Forecasts are estimates:** the models learn from past daily sales only. They do not know about holidays, discounts or price changes.
- **Login after refresh:** refreshing the browser ends the session, so the user must sign in again.

## 15. Authors

| Name | GitHub |
|---|---|
| **Eshaal Atif** | [@eshaal22](https://github.com/eshaal22) |
| **Hareem Rafiq** | |

Developed by **Hareem & Eshaal**.
