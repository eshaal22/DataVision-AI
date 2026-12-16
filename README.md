 <div align="center">

# 💜 DataVision AI

### AI-POWERED BUSINESS INTELLIGENCE ASSISTANT

**Smarter Data. Sharper Decisions.**

<img src="https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/Streamlit-Application-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
<img src="https://img.shields.io/badge/Machine_Learning-Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" />
<img src="https://img.shields.io/badge/Supabase-Database-3FCF8E?style=for-the-badge&logo=supabase&logoColor=white" />

<img src="https://img.shields.io/badge/Status-In_Development-713BDB?style=flat-square" />
<img src="https://img.shields.io/badge/Domain-Data_Analytics-F04491?style=flat-square" />
<img src="https://img.shields.io/badge/Focus-AI_&_Business_Intelligence-18B8A6?style=flat-square" />

---

**Transform raw sales data into meaningful business intelligence.**

An intelligent analytics platform combining data preparation, interactive visualizations, customer segmentation, and machine learning-based sales forecasting.

</div>

---

## 📑 Table of Contents

- [About the Project](#-about-the-project)
- [Core Features](#-core-features)
- [How It Works](#-how-it-works)
- [AI and Machine Learning](#-ai-and-machine-learning)
- [Technology Stack](#-technology-stack)
- [Project Architecture](#-project-architecture)
- [Installation and Setup](#-installation-and-setup)
- [Database Configuration](#-database-configuration)
- [Testing](#-testing)
- [Application Preview](#-application-preview)
- [Project Roadmap](#-project-roadmap)
- [Developers](#-developers)

---

## 🚀 About the Project

DataVision AI is an AI-powered business intelligence application designed to help businesses understand their sales data and make informed decisions.

Businesses generate large amounts of data, but converting that information into meaningful insights can be challenging.

DataVision AI simplifies this process by bringing essential analytics and machine learning capabilities into one interactive platform.

### Our Mission

Make business analytics more accessible by transforming complex sales data into understandable insights and predictions.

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
- Interactive filters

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

## 🔄 How DataVision AI Works

<div align="center">

<table>
<tr>
<td align="center" width="30%">

### 01 📤

**Upload Dataset**

<sub>Import sales data using CSV files.</sub>

</td>
<td align="center">➜</td>
<td align="center" width="30%">

### 02 🧹

**Clean Data**

<sub>Validate, process, and prepare the dataset.</sub>

</td>
</tr>
<tr>
<td align="center">⬇️</td>
<td align="center">⬇️</td>
<td align="center">⬇️</td>
</tr>
<tr>
<td align="center">

### 03 📊

**Sales Analytics**

<sub>Explore revenue, products, and trends.</sub>

</td>
<td align="center">➜</td>
<td align="center">

### 04 👥

**Customer Segmentation**

<sub>Discover customer groups using RFM and clustering.</sub>

</td>
</tr>
<tr>
<td align="center">⬇️</td>
<td align="center">⬇️</td>
<td align="center">⬇️</td>
</tr>
<tr>
<td align="center">

### 05 🔮

**Sales Forecasting**

<sub>Predict future sales using machine learning.</sub>

</td>
<td align="center">➜</td>
<td align="center">

### 06 💡

**Business Insights**

<sub>Generate insights and downloadable reports.</sub>

</td>
</tr>
</table>

</div>

---

## 🧠 AI & Machine Learning

DataVision AI uses machine learning techniques to support predictive analytics and customer understanding.

| Algorithm | Application |
|---|---|
| Random Forest Regression | Sales forecasting |
| Gradient Boosting Regression | Sales forecasting |
| K-Means Clustering | Customer segmentation |
| RFM Analysis | Customer value and behavior analysis |

### Model Evaluation

Forecasting models are evaluated using:

- **MAE:** Mean Absolute Error
- **RMSE:** Root Mean Squared Error
- **R² Score:** Coefficient of Determination

A chronological training and testing split is used for forecasting to respect the time-based nature of sales data.

---

## 🛠️ Technology Stack

<div align="center">

### Programming & Development

<img src="https://skillicons.dev/icons?i=python,vscode,git,github" />

### Data Processing & Machine Learning

<img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" />
<img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white" />
<img src="https://img.shields.io/badge/Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" />
<img src="https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white" />

### Application & Database

<img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
<img src="https://img.shields.io/badge/Supabase-3FCF8E?style=for-the-badge&logo=supabase&logoColor=white" />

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

*This is an illustrative structure. Update it to reflect the actual final repository.*

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.13 or compatible version
- Git
- Visual Studio Code
- Supabase project and credentials

### 01. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/DataVision-AI.git
```

### 02. Navigate to the Project

```bash
cd DataVision-AI
```

### 03. Create a Virtual Environment

```bash
py -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 04. Install Dependencies

```bash
py -m pip install -r requirements.txt
```

### 05. Configure Environment Variables

Configure the Supabase credentials required by your application.

Keep credentials in a local `.env` file or Streamlit secrets. Never commit private credentials to GitHub.

### 06. Run the Application

```bash
streamlit run app.py
```

The application should open in your browser.

---

## 🗄️ Database Configuration

DataVision AI uses Supabase for authentication and business profile management.

The profile information includes:

| Field | Description |
|---|---|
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

Automated tests cover the major data processing and machine learning modules.

Run the complete test suite:

```bash
py -m unittest discover -s tests -v
```

Run an individual module:

```bash
py -m unittest tests.test_data_validation -v
```

**Development testing record:** 51 individual tests have passed across the test modules. Run the complete suite again before the final release.

---

## 🖼️ Application Preview

Add screenshots of the actual application after finalizing the interface.

<div align="center">

| Dashboard | Sales Analytics |
|---|---|
| `images/dashboard.png` | `images/analytics.png` |

| Customer Segmentation | Sales Forecasting |
|---|---|
| `images/segmentation.png` | `images/forecasting.png` |

</div>

---

## 🛣️ Project Roadmap

- [x] User authentication and business profiles
- [x] Dataset upload and validation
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

## 👩‍💻 Project Team

<div align="center">

### Built with curiosity, collaboration, and data.

**Hareem & Eshaal**

Developers of DataVision AI

</div>

---

<div align="center">

# 💜 DataVision AI

### Smarter Data. Sharper Decisions.

*Turning business data into meaningful intelligence.*

<img src="https://img.shields.io/badge/Made_with-Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/Powered_by-AI-713BDB?style=for-the-badge" />
<img src="https://img.shields.io/badge/Built_by-Hareem_%26_Eshaal-F04491?style=for-the-badge" />

</div>
