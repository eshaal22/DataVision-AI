<!-- ===================================================== -->
<!--                 DATAVISION AI README                 -->
<!-- ===================================================== -->

<div align="center">

<img src="images/logo.png" width="115" alt="DataVision AI Logo"/>

# DataVision AI

### AI-POWERED BUSINESS INTELLIGENCE ASSISTANT

**Smarter Data. Sharper Decisions.**

<p>
  <img src="https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Streamlit-Application-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white"/>
  <img src="https://img.shields.io/badge/Machine_Learning-Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white"/>
  <img src="https://img.shields.io/badge/Supabase-Database-3FCF8E?style=for-the-badge&logo=supabase&logoColor=white"/>
</p>

<p>
  <img src="https://img.shields.io/badge/Project-Under_Development-713BDB?style=flat-square"/>
  <img src="https://img.shields.io/badge/Domain-Data_Analytics-F04491?style=flat-square"/>
  <img src="https://img.shields.io/badge/Focus-AI_%26_Business_Intelligence-18B8A6?style=flat-square"/>
</p>

---

**Transform raw sales data into meaningful business intelligence.**

An intelligent analytics platform that combines data preparation, interactive visualizations, customer segmentation, and machine learning-based sales forecasting to help businesses make informed decisions.

</div>

---

## ◈ Explore DataVision AI

<div align="center">

| 📊 Analytics | 🤖 Intelligence | 🔮 Prediction |
|:---:|:---:|:---:|
| Understand sales performance | Discover customer patterns | Forecast future sales |
| Visualize business data | Generate business insights | Evaluate ML models |

</div>

## ✦ About the Project

DataVision AI is an AI-powered business intelligence application designed to simplify the way businesses analyze their sales data.

Businesses collect valuable information every day, but extracting meaningful insights from large datasets can be difficult.

DataVision AI brings essential analytics capabilities into one interactive platform, allowing users to upload datasets, prepare their data, explore performance, understand customer behavior, and predict future sales.

**Our mission:** Make data analytics more accessible and turn business data into actionable insights.

---

## ✨ Core Features

<table>
<tr>
<td width="50%" valign="top">

### 🔐 Authentication & Profiles

- User registration and login
- Business profile management
- Supabase authentication
- Business information storage

</td>
<td width="50%" valign="top">

### 📂 Data Management

- CSV dataset upload
- Data validation
- Missing-value handling
- Duplicate detection
- Data cleaning and preparation

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 📈 Sales Analytics

- Revenue and sales KPIs
- Product performance analysis
- Sales trend visualization
- Country and market analysis
- Interactive data filters

</td>
<td width="50%" valign="top">

### 👥 Customer Segmentation

- RFM analysis
- Customer behavior analysis
- K-Means clustering
- Customer group identification

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🔮 Sales Forecasting

- Random Forest Regression
- Gradient Boosting Regression
- Future sales predictions
- Model performance comparison

</td>
<td width="50%" valign="top">

### 💡 Business Intelligence

- Business performance insights
- Sales pattern identification
- Analytical summaries
- Downloadable PDF reports

</td>
</tr>
</table>

---

## 🧠 AI & Machine Learning

DataVision AI integrates machine learning techniques to support predictive analytics and customer understanding.

<div align="center">

| Algorithm | Application |
|:---|:---|
| 🌳 Random Forest Regression | Sales forecasting |
| ⚡ Gradient Boosting Regression | Sales forecasting |
| 🎯 K-Means Clustering | Customer segmentation |
| 📊 RFM Analysis | Customer value and behavior analysis |

</div>

### Model Evaluation

Forecasting models are evaluated using:

- **MAE:** Mean Absolute Error
- **RMSE:** Root Mean Squared Error
- **R² Score:** Coefficient of Determination

A chronological training/testing split is used for time-based forecasting to avoid randomly mixing future and past observations.

---

## ⚙️ Technology Stack

<div align="center">

### Programming & Application

<img src="https://skillicons.dev/icons?i=python,vscode,git,github"/>

### Data & Machine Learning

<img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white"/>
<img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white"/>
<img src="https://img.shields.io/badge/Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white"/>
<img src="https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white"/>

### Framework & Database

<img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white"/>
<img src="https://img.shields.io/badge/Supabase-3FCF8E?style=for-the-badge&logo=supabase&logoColor=white"/>

</div>

---

## 🔄 How It Works

<div align="center">

```mermaid
flowchart TD
    A([User Login]) --> B[Upload Sales Dataset]
    B --> C[Data Validation]
    C --> D[Data Cleaning]
    D --> E[Sales Analytics]
    E --> F[Customer Segmentation]
    E --> G[Sales Forecasting]
    F --> H[Business Insights]
    G --> H
    H --> I[Generate Reports]

    style A fill:#713BDB,color:#fff
    style B fill:#17152F,color:#fff
    style C fill:#17152F,color:#fff
    style D fill:#17152F,color:#fff
    style E fill:#713BDB,color:#fff
    style F fill:#17152F,color:#fff
    style G fill:#17152F,color:#fff
    style H fill:#F04491,color:#fff
    style I fill:#18B8A6,color:#fff
```

</div>

---

## 📸 Application Preview

<div align="center">

| Dashboard | Sales Analytics |
|:---:|:---:|
| *Add dashboard screenshot here* | *Add analytics screenshot here* |
| `images/dashboard.png` | `images/analytics.png` |

| Customer Segmentation | Sales Forecasting |
|:---:|:---:|
| *Add segmentation screenshot here* | *Add forecasting screenshot here* |
| `images/segmentation.png` | `images/forecasting.png` |

</div>

---

## 📁 Project Architecture

```text
DataVision-AI/
│
├── app.py
├── requirements.txt
├── README.md
│
├── backend/
│   ├── authentication.py
│   ├── data_loader.py
│   ├── data_validation.py
│   ├── forecasting.py
│   └── performance.py
│
├── database/
│   ├── supabase_client.py
│   └── user_queries.py
│
├── frontend/
│   ├── pages/
│   │   ├── login.py
│   │   ├── register.py
│   │   ├── data_cleaning.py
│   │   ├── sales_analytics.py
│   │   ├── customer_segmentation.py
│   │   ├── sales_forecasting.py
│   │   └── business_insights.py
│   │
│   └── components/
│
├── models/
│   ├── customer_clustering.py
│   ├── random_forest.py
│   ├── gradient_boosting.py
│   └── model_training.py
│
├── tests/
│   ├── test_data_validation.py
│   ├── test_preprocessing.py
│   ├── test_customer_clustering.py
│   ├── test_forecasting.py
│   ├── test_gradient_boosting.py
│   ├── test_model_training.py
│   └── test_database.py
│
├── assets/
├── images/
└── data/
```

*The directory tree is illustrative. Update it to match the final repository.*

---

## 🚀 Installation & Setup

### Prerequisites

- Python 3.13 or compatible version
- Git
- Visual Studio Code (recommended)
- Supabase project and credentials

### 01 — Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/DataVision-AI.git
```

### 02 — Open the Project

```bash
cd DataVision-AI
```

### 03 — Create a Virtual Environment

```bash
py -m venv .venv
```

Activate on Windows:

```bash
.venv\Scripts\activate
```

### 04 — Install Dependencies

```bash
py -m pip install -r requirements.txt
```

### 05 — Configure Supabase

Set the environment variables required by your Supabase client.

Keep credentials in your local `.env` file or Streamlit secrets. Never commit secret keys to GitHub.

### 06 — Launch DataVision AI

```bash
streamlit run app.py
```

---

## 🗄️ Database

DataVision AI uses Supabase to support authentication and business profile management.

The profile information includes:

| Field | Description |
|:---|:---|
| Full Name | User's name |
| Business Name | Business identification |
| Business Type | Type of business |
| Industry | Business industry |
| Business Size | Business scale |
| Country | Business location |
| Product Range | Products offered |
| Business Goal | Business objectives |

---

## 🧪 Testing

Automated tests cover the major data and machine learning modules.

Run the complete test suite:

```bash
py -m unittest discover -s tests -v
```

Run an individual test module:

```bash
py -m unittest tests.test_data_validation -v
```

**Development testing record:** 51 individual tests have passed across the test modules. The complete test suite should be run again before the final release.

---

## 🛣️ Roadmap

- [x] User authentication and business profiles
- [x] Dataset upload and data validation
- [x] Data cleaning and preprocessing
- [x] Sales analytics
- [x] Customer segmentation
- [x] Machine learning forecasting
- [x] Business insights interface
- [x] Automated module tests
- [ ] Final application polish
- [ ] Final documentation and screenshots
- [ ] Free cloud deployment

---

## 👩‍💻 Meet the Developers

<div align="center">

### Built with curiosity, collaboration, and data.

**Hareem & Eshaal**

Developers of DataVision AI

</div>

---

<div align="center">

## 💜 DataVision AI

### Smarter Data. Sharper Decisions.

*Turning business data into meaningful intelligence.*

<img src="https://img.shields.io/badge/Made_with-Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/Powered_by-AI-713BDB?style=for-the-badge"/>
<img src="https://img.shields.io/badge/Built_by-Hareem_%26_Eshaal-F04491?style=for-the-badge"/>

</div>
