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
| Excel files | openpyxl, python-calamine, xlrd | Reading Excel files |
| PDF reports | ReportLab | Building the executive PDF |
| Accounts | Supabase Auth | Sign-up, sign-in and password reset |
| Database | Supabase PostgreSQL | User profiles and feedback |
| File storage | Supabase Storage | Original and cleaned datasets |
| Settings | python-dotenv, Streamlit secrets | Loading private settings |
| Testing | pytest, unittest | 64 automated tests |

## 4. System Architecture

The app is a single Streamlit program. Pages call Python functions directly, and those functions talk to Supabase over HTTPS.

```text
                          +------------------------------------------+
                          |                   USER                   |
                          +------------------------------------------+
                          | Web browser on a computer or phone       |
                          +------------------------------------------+
                                                |
                                                |  HTTPS + WebSocket
                                                v
+----------------------------------------------------------------------------------------------+
|          STREAMLIT FRONTEND   (app.py -> main() routes by st.session_state["page"])          |
+----------------------------------------------------------------------------------------------+
|                                                                                              |
| +----------------------+  +----------------------------------------+  +--------------------+ |
| |     PUBLIC PAGES     |  |   WORKSPACE PAGES  (login required)    |  |     COMPONENTS     | |
| +----------------------+  +----------------------------------------+  +--------------------+ |
| | login.py             |  | dashboard.py        data_upload.py     |  | shell.py           | |
| | register.py          |  | data_cleaning.py    sales_analytics.py |  | ui.py              | |
| |                      |  | sales_forecasting.py                   |  | data_cache.py      | |
| |                      |  | customer_segmentation.py               |  | dataset_session.py | |
| |                      |  | business_insights.py                   |  |                    | |
| +----------------------+  +----------------------------------------+  +--------------------+ |
|                                                                                              |
+----------------------------------------------------------------------------------------------+
                                                |
                                                |  Direct Python function calls
                                                v
+----------------------------------------------------------------------------------------------+
|                                     BACKEND AND ML LAYER                                     |
+----------------------------------------------------------------------------------------------+
|                                                                                              |
| +--------------------------+  +---------------------------+  +-----------------------------+ |
| |    ACCOUNTS AND FILES    |  |      DATABASE ACCESS      |  |       MACHINE LEARNING      | |
| +--------------------------+  +---------------------------+  +-----------------------------+ |
| | backend/                 |  | database/                 |  | backend/forecasting.py      | |
| |   authentication.py      |  |   supabase_client.py      |  | models/                     | |
| |   dates.py               |  |   feedback_queries.py     |  |   model_training.py         | |
| |   performance.py         |  |   connection_errors.py    |  |   random_forest.py          | |
| |                          |  |                           |  |   gradient_boosting.py      | |
| |                          |  |                           |  |   customer_clustering.py    | |
| +--------------------------+  +---------------------------+  +-----------------------------+ |
|                                                                                              |
+----------------------------------------------------------------------------------------------+
                                                |
                                                |  HTTPS through get_supabase()
                                                v
+----------------------------------------------------------------------------------------------+
|                                        SUPABASE CLOUD                                        |
+----------------------------------------------------------------------------------------------+
|                                                                                              |
| +--------------------------+  +---------------------------+  +-----------------------------+ |
| |           AUTH           |  |         POSTGRESQL        |  |           STORAGE           | |
| +--------------------------+  +---------------------------+  +-----------------------------+ |
| | auth.users               |  | public.profiles           |  | Bucket: user-datasets       | |
| | Sign-up, sign-in,        |  | public.feedback           |  | {user_id}/original/...      | |
| | email links,             |  |                           |  | {user_id}/cleaned/...       | |
| | password reset           |  |                           |  |                             | |
| +--------------------------+  +---------------------------+  +-----------------------------+ |
|                                                                                              |
+----------------------------------------------------------------------------------------------+
```

**How a request moves through the system**

1. The user opens a page or clicks a button in the browser.
2. Streamlit reruns `app.py`, and `main()` shows the current page.
3. The page calls a backend, database or machine learning function.
4. Functions that need saved data reach Supabase through `get_supabase()`.
5. The page shows the result as cards, charts, tables or downloads.

## 5. Authentication and API Flow

### 5.1 Page routing and login check

```text
                       +------------------------------------------------+
                       |                app.py -> main()                |
                       +------------------------------------------------+
                       | 1. load_dotenv() reads .env                    |
                       | 2. _configure_app() -> init_auth_state()       |
                       | 3. _apply_theme_tokens()                       |
                       | 4. Read st.session_state["page"]               |
                       +------------------------------------------------+
                                                |
                       +------------------------+------------------------+
                       v                                                 v
+--------------------------------------------+    +--------------------------------------------+
|           "Login" or "Register"            |    |             Any workspace page             |
+--------------------------------------------+    +--------------------------------------------+
| show_login_page()                          |    | _require_login() checks                    |
| show_register_page()                       |    | st.session_state["user"]["id"]             |
|                                            |    |                                            |
| No account needed                          |    | Signed in -> show the page                 |
|                                            |    | Signed out -> back to Login                |
+--------------------------------------------+    +--------------------------------------------+
```

### 5.2 Connecting to Supabase

```text
                +--------------------------------------------------------------+
                |         get_supabase()   database/supabase_client.py         |
                +--------------------------------------------------------------+
                | load_dotenv(ENV_FILE)                                        |
                +--------------------------------------------------------------+
                                                |
                                                v
             +--------------------------------------------------------------------+
             |  _read_setting("SUPABASE_URL") and _read_setting("SUPABASE_KEY")   |
             +--------------------------------------------------------------------+
             | 1. Streamlit secrets                                               |
             | 2. Environment variable or .env                                    |
             | Removes spaces and quotes                                          |
             +--------------------------------------------------------------------+
                                                |
                                                |  Missing value -> SupabaseConfigError
                                                v
                +--------------------------------------------------------------+
                |                       _clean_url(url)                        |
                +--------------------------------------------------------------+
                | Must start with https:// and end with .supabase.co           |
                +--------------------------------------------------------------+
                                                |
                                                |  Invalid address -> SupabaseConfigError
                                                v
                +--------------------------------------------------------------+
                |    _create_supabase_client(url, key)   @st.cache_resource    |
                +--------------------------------------------------------------+
                | create_client() runs once, then the client is reused         |
                +--------------------------------------------------------------+
```

### 5.3 Register

```text
                +--------------------------------------------------------------+
                |              register.py   show_register_page()              |
                +--------------------------------------------------------------+
                | Checks the required fields and a 6+ character password       |
                +--------------------------------------------------------------+
                                                |
                                                v
                +--------------------------------------------------------------+
                |        register_user(...)   backend/authentication.py        |
                +--------------------------------------------------------------+
                | get_app_url() -> link address for the confirmation email     |
                | auth.sign_up() with the profile saved as user metadata       |
                +--------------------------------------------------------------+
                                                |
                                                |  POST /auth/v1/signup
                                                v
                +--------------------------------------------------------------+
                |                        SUPABASE AUTH                         |
                +--------------------------------------------------------------+
                | Creates the account in auth.users                            |
                +--------------------------------------------------------------+
                                                |
                       +------------------------+------------------------+
                       v                                                 v
+--------------------------------------------+    +--------------------------------------------+
|           Email confirmation OFF           |    |           Email confirmation ON            |
+--------------------------------------------+    +--------------------------------------------+
| Supabase returns a session                 |    | User clicks the emailed link               |
|                                            |    | and returns to /?confirmed=1               |
| register_user() saves the row              |    |                                            |
| in public.profiles at once                 |    | First login creates the row                |
|                                            |    | in public.profiles                         |
+--------------------------------------------+    +--------------------------------------------+
```

### 5.4 Login

```text
                +--------------------------------------------------------------+
                |                 login.py   _render_sign_in()                 |
                +--------------------------------------------------------------+
                | Email and password form                                      |
                +--------------------------------------------------------------+
                                                |
                                                v
                +--------------------------------------------------------------+
                |                 login_user(email, password)                  |
                +--------------------------------------------------------------+
                | auth.sign_in_with_password()                                 |
                +--------------------------------------------------------------+
                                                |
                                                |  POST /auth/v1/token?grant_type=password
                                                v
                +--------------------------------------------------------------+
                |                        SUPABASE AUTH                         |
                +--------------------------------------------------------------+
                | Checks the password and returns a session (JWT)              |
                +--------------------------------------------------------------+
                                                |
                       +------------------------+------------------------+
                       v                                                 v
+--------------------------------------------+    +--------------------------------------------+
|          REJECTED OR UNREACHABLE           |    |                  ACCEPTED                  |
+--------------------------------------------+    +--------------------------------------------+
| {"success": False, "message": ...}         |    | st.session_state["user"] = {id, email}     |
|                                            |    |                                            |
| connection_message() replaces raw          |    | _ensure_user_profile()                     |
| network errors with plain words            |    |   load or create public.profiles row       |
|                                            |    |                                            |
|                                            |    | restore_user_dataset()                     |
|                                            |    |   reload original + cleaned files          |
+--------------------------------------------+    +--------------------------------------------+
                                                                         |
                                                                         v
                                                  +--------------------------------------------+
                                                  |             page = "Dashboard"             |
                                                  +--------------------------------------------+
```

### 5.5 Forgot password and reset password

```text
+----------------------------------------------------------------------------------------------+
|                                   PART 1: FORGOT PASSWORD                                    |
+----------------------------------------------------------------------------------------------+
| login.py   _render_forgot_password()                                                         |
| request_password_reset(email)                                                                |
|   checks the email format, then calls auth.reset_password_for_email()                        |
+----------------------------------------------------------------------------------------------+
                                                |
                                                |  POST /auth/v1/recover
                                                v
+----------------------------------------------------------------------------------------------+
|                                        SUPABASE AUTH                                         |
+----------------------------------------------------------------------------------------------+
| Emails a one-time link:  {APP_URL}/?token_hash=...&type=recovery                             |
| The screen shows the same message whether or not the account exists                          |
+----------------------------------------------------------------------------------------------+
                                                |
                                                |  User clicks the link
                                                v
+----------------------------------------------------------------------------------------------+
|                                  PART 2: SET A NEW PASSWORD                                  |
+----------------------------------------------------------------------------------------------+
| login.py   _reset_token() finds the token, _render_new_password() shows the form             |
| complete_password_reset(token_hash, new_password)                                            |
|   uses its own private Supabase client, not the shared one                                   |
+----------------------------------------------------------------------------------------------+
                                                |
                                                |  POST /auth/v1/verify
                                                |  PUT  /auth/v1/user
                                                v
+----------------------------------------------------------------------------------------------+
|                                        SUPABASE AUTH                                         |
+----------------------------------------------------------------------------------------------+
| Checks the token once, then saves the new password                                           |
+----------------------------------------------------------------------------------------------+
                                                |
                                                v
+----------------------------------------------------------------------------------------------+
|                                        BACK TO LOGIN                                         |
+----------------------------------------------------------------------------------------------+
| "Your password has been changed. Please sign in with your new password."                     |
+----------------------------------------------------------------------------------------------+
```

### 5.6 Session handling

Streamlit keeps each visitor's data in `st.session_state`. These are the main keys at each stage:

```text
+--------------------------+     +--------------------------+     +--------------------------+
|          LOGIN           |     |      USING THE APP       |     |          LOGOUT          |
+--------------------------+     +--------------------------+     +--------------------------+
| user                     |     | uploaded_dataset         |     | logout_user()            |
| user_profile             | --> | cleaned_sales_dataset    | --> | auth.sign_out()          |
| page                     |     | cleaning_report          |     | Clears user and data     |
| dataset_restore_checked  |     | dashboard_dark_mode      |     | Saved files are kept     |
+--------------------------+     +--------------------------+     +--------------------------+
```

Refreshing the browser starts a new session, so the user signs in again and their saved files are restored.

### 5.7 Function reference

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

### 5.8 Supabase API calls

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

```text
            +----------------------------------------------------------------------+
            |               auth.users   (managed by Supabase Auth)                |
            +----------------------------------------------------------------------+
            | PK  id                   uuid                                        |
            |     email                text                                        |
            |     raw_user_meta_data   jsonb   (profile answers from Register)     |
            +----------------------------------------------------------------------+
                                                |
                           +--------------------+----------------------------+
                           v                                                 v
+----------------------------------------------------+    +------------------------------------+
|                  public.profiles                   |    |   Storage bucket: user-datasets    |
+----------------------------------------------------+    +------------------------------------+
| PK  id              = auth.users.id                |    | First folder = auth.users.id       |
|     full_name       User's full name               |    |                                    |
|     business_name   Name of the business           |    | {user_id}/original/                |
|     business_type   Type of business               |    |   {sha256}_{filename}              |
|     industry        Industry                       |    |                                    |
|     business_size   Size of the business           |    | {user_id}/cleaned/                 |
|     country         Country                        |    |   cleaned_sales.csv.gz             |
|     product_range   Products offered               |    |                                    |
|     business_goal   Main goal                      |    | One user has many                  |
|     created_at      When the row was created       |    | original files and                 |
|                                                    |    | one cleaned file                   |
| One profile per user (1 : 1)                       |    |                                    |
+----------------------------------------------------+    +------------------------------------+

+----------------------------------------------------------------------------------------------+
|                              public.feedback   (no foreign key)                              |
+----------------------------------------------------------------------------------------------+
| PK  id           bigserial                                                                   |
|     user_email   text          Copied from the signed-in user, may be empty                  |
|     rating       int           CHECK (rating between 1 and 5)                                |
|     comment      text          Optional                                                      |
|     created_at   timestamptz   DEFAULT now()                                                 |
+----------------------------------------------------------------------------------------------+
```

**Relationships**

| From | To | Type | How they are linked |
|---|---|---|---|
| `profiles.id` | `auth.users.id` | One to one | The app saves the user's Auth ID as the profile ID |
| Storage folder | `auth.users.id` | One user to many files | The first folder in the path is the user's ID |
| `feedback.user_email` | `auth.users.email` | Not enforced | Plain text copy, not a foreign key |

### Setup SQL

`database/schema.sql` is currently empty. To set up a **new** Supabase project, create a private Storage bucket named `user-datasets`, then run this in the SQL Editor. The column names and the `feedback` table match the project. The `profiles` column types, its foreign key and all the security policies are recommended settings, so compare them with an existing database before changing it.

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

```text
+----------------------------------------------------------------------------------------------+
|                        1. DATA UPLOAD   frontend/pages/data_upload.py                        |
+----------------------------------------------------------------------------------------------+
| _load_file() reads CSV, TSV, TXT, GZ or Excel into a pandas DataFrame                        |
| _save_dataset_to_storage() keeps the original file in Supabase Storage                       |
+----------------------------------------------------------------------------------------------+
                                                |
                                                |  st.session_state["uploaded_dataset"]
                                                v
+----------------------------------------------------------------------------------------------+
|          2. DATA CLEANING   frontend/pages/data_cleaning.py -> _prepare_cleaning()           |
+----------------------------------------------------------------------------------------------+
| Removes duplicate rows                                                                       |
| Separates cancelled orders, returns, invalid records and missing dates                       |
| save_cleaned_dataset() stores the clean rows as cleaned_sales.csv.gz                         |
+----------------------------------------------------------------------------------------------+
                                                |
                                                |  st.session_state["cleaned_sales_dataset"]
               +--------------------------------+--------------------------------+
               v                                v                                v
+----------------------------+  +------------------------------+  +----------------------------+
|      3A. FORECASTING       |  |       3B. SEGMENTATION       |  |   3C. ANALYTICS (no ML)    |
+----------------------------+  +------------------------------+  +----------------------------+
| prepare_daily_sales()      |  | prepare_customer_data()      |  | _prepare_analytics_data()  |
| create_forecasting_        |  | add_rfm_scores()             |  | _prepare_business_data()   |
|   features()               |  |                              |  |                            |
|                            |  | StandardScaler               |  | KPIs, rankings, trends     |
| Random Forest              |  |   then                       |  | and rule-based insights    |
|   versus                   |  | K-Means (2 to 5 groups)      |  |                            |
| Gradient Boosting          |  |                              |  |                            |
|                            |  | Groups get names from        |  |                            |
| Lowest MAE wins            |  | their buying behaviour       |  |                            |
+----------------------------+  +------------------------------+  +----------------------------+
               |                                |                                |
               v                                v                                v
+----------------------------+  +------------------------------+  +----------------------------+
|           OUTPUT           |  |            OUTPUT            |  |           OUTPUT           |
+----------------------------+  +------------------------------+  +----------------------------+
| 7, 30 or 90 day forecast   |  | Named customer groups        |  | Interactive Plotly charts  |
| Actual vs estimated chart  |  | Bar, pie, scatter charts     |  | Filters and tables         |
| Accuracy table             |  | CSV download                 |  | PDF and CSV reports        |
| CSV download               |  |                              |  |                            |
+----------------------------+  +------------------------------+  +----------------------------+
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

```text
+----------------------------------------------------------------------------------------------+
|                                  prepare_daily_sales(data)                                   |
+----------------------------------------------------------------------------------------------+
| Drops cancelled and non-positive sales, then totals sales per day                            |
| Fills days without sales with 0                                                              |
+----------------------------------------------------------------------------------------------+
                                                |
                                                v
+----------------------------------------------------------------------------------------------+
|                    create_forecasting_features(daily_sales)   11 features                    |
+----------------------------------------------------------------------------------------------+
| Calendar:  day_of_week  day_of_month  month  quarter  day_of_year  is_weekend                |
| History:   lag_1  lag_7  lag_14  rolling_mean_7  rolling_mean_14                             |
+----------------------------------------------------------------------------------------------+
                                                |
                                                v
+----------------------------------------------------------------------------------------------+
|                               train_and_evaluate_models(X, y)                                |
+----------------------------------------------------------------------------------------------+
| Split by date:  oldest 80% trains the models, newest 20% tests them                          |
+----------------------------------------------------------------------------------------------+
                                                |
               +--------------------------------+--------------------------------+
               v                                v                                v
+----------------------------+  +------------------------------+  +----------------------------+
|       Random Forest        |  |      Gradient Boosting       |  |      Weekly Baseline       |
+----------------------------+  +------------------------------+  +----------------------------+
| create_random_forest()     |  | create_gradient_boosting()   |  | Same weekday last week     |
| 200 trees, max_depth 12    |  | 200 trees, max_depth 3       |  | For comparison only        |
|                            |  | learning_rate 0.05           |  |                            |
+----------------------------+  +------------------------------+  +----------------------------+
                                                |
                                                |  Compare MAE, RMSE and R2
                                                v
+----------------------------------------------------------------------------------------------+
|                                          BEST MODEL                                          |
+----------------------------------------------------------------------------------------------+
| The ML model with the lowest MAE is trained again on all the data                            |
+----------------------------------------------------------------------------------------------+
                                                |
                                                v
+----------------------------------------------------------------------------------------------+
|                      create_forecast(model, daily_sales, days, columns)                      |
+----------------------------------------------------------------------------------------------+
| Predicts one day at a time and feeds each prediction into the next day                       |
+----------------------------------------------------------------------------------------------+
```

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

```text
+----------------------------------------------------------------------------------------------+
|                       prepare_customer_data(df)   one row per customer                       |
+----------------------------------------------------------------------------------------------+
| recency   total_orders   total_spent   total_items   average_order_value                     |
+----------------------------------------------------------------------------------------------+
                                                |
                                                v
+----------------------------------------------------------------------------------------------+
|                                  add_rfm_scores(customers)                                   |
+----------------------------------------------------------------------------------------------+
| Scores Recency, Frequency and Monetary value from 1 to 5                                     |
+----------------------------------------------------------------------------------------------+
                                                |
                                                v
+----------------------------------------------------------------------------------------------+
|                       cluster_customers(customers, number_of_groups=4)                       |
+----------------------------------------------------------------------------------------------+
| 1. log1p() reduces the effect of very large values                                           |
| 2. StandardScaler puts recency, orders, spending and items on the same scale                 |
| 3. KMeans(n_init=10, random_state=42) forms the groups                                       |
+----------------------------------------------------------------------------------------------+
                                                |
                                                v
+----------------------------------------------------------------------------------------------+
|                                       CUSTOMER GROUPS                                        |
+----------------------------------------------------------------------------------------------+
| High-Value   |   At-Risk   |   Frequent   |   Occasional   |   Customer Group N              |
+----------------------------------------------------------------------------------------------+
```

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

You need Python 3.13, Git and a Supabase project prepared as described in [Database Schema](#6-database-schema).

**1. Download the project**

```powershell
git clone https://github.com/eshaal22/DataVision-AI.git
cd DataVision-AI
```

**2. Create a virtual environment**

```powershell
py -3.13 -m venv .venv
```

**3. Activate it**

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

CMD:

```bat
.venv\Scripts\activate.bat
```

If PowerShell blocks the script, run this first. It only affects the current window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

**4. Install the packages**

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install reportlab python-calamine xlrd pyxlsb
```

The last line is needed because these packages are not in `requirements.txt` yet:

| Package | Needed for |
|---|---|
| `reportlab` | The executive PDF report |
| `python-calamine` | Restoring saved `.xlsx` and `.xlsm` files |
| `xlrd` | Reading `.xls` files |
| `pyxlsb` | Reading `.xlsb` files |

**5. Create the `.env` file**

```powershell
notepad .env
```

Add the values from [Environment Variables](#9-environment-variables), then save the file.

**6. Start the app**

```powershell
python -m streamlit run app.py
```

Open `http://localhost:8501`. Press `Ctrl + C` in the terminal to stop the app.

## 11. Deployment Guide

```text
+------------------------+       +--------------------------+       +------------------------+
|         GITHUB         |       |          RENDER          |       |        SUPABASE        |
+------------------------+       +--------------------------+       +------------------------+
| eshaal22/              | ----> | Installs packages        | ----> | Auth, PostgreSQL       |
| DataVision-AI          |       | Runs app.py              |       | and Storage            |
| Branch: main           |       | Holds the secrets        |       |                        |
+------------------------+       +--------------------------+       +------------------------+
```

### 11.1 Create the Render service

1. Push the project to GitHub.
2. In Render, choose **New**, then **Web Service**, and connect the repository.
3. Enter these settings:

| Setting | Value |
|---|---|
| Language | Python 3 |
| Branch | `main` |
| Build Command | `pip install -r requirements.txt reportlab python-calamine xlrd pyxlsb` |
| Start Command | `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true` |
| Health Check Path | `/_stcore/health` |

4. Add these environment variables:

| Variable | Value |
|---|---|
| `PYTHON_VERSION` | `3.13.7` |
| `SUPABASE_URL` | Your Supabase project address |
| `SUPABASE_KEY` | Your publishable or `anon` key |
| `APP_URL` | Your Render address, without a slash at the end |

5. Deploy the service. If you only learn the Render address after the first deploy, add `APP_URL` then and deploy again.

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
| "Could not create PDF" | `reportlab` is not installed | Run `python -m pip install reportlab` |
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
