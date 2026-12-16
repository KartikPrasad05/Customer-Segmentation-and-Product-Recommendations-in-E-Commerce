# Shopper Spectrum – E-Commerce Customer Segmentation & Product Recommendations

An end-to-end Machine Learning project that analyzes e-commerce customer purchasing behavior, segments customers using RFM analysis and K-Means clustering, and generates product recommendations using collaborative filtering.

## Project Overview

Shopper Spectrum helps businesses understand customer behavior and discover purchasing patterns through data analysis and machine learning.

The project focuses on two major functionalities:

1. **Customer Segmentation:** Groups customers into meaningful segments based on their Recency, Frequency, and Monetary (RFM) values.
2. **Product Recommendations:** Recommends similar products based on customer purchasing patterns using a nearest-neighbors approach.

An interactive Streamlit dashboard brings these functionalities together with analytics, visualizations, and model insights.

## Key Features

- Data cleaning and preprocessing.
- Exploratory Data Analysis (EDA).
- RFM feature engineering.
- Customer segmentation using K-Means clustering.
- Optimal cluster evaluation using the Silhouette Score and Inertia.
- Customer segment profiling.
- Product similarity analysis.
- Product recommendations using Nearest Neighbors.
- Interactive Streamlit dashboard.
- Visual analytics and model performance insights.

## Machine Learning Workflow

### 1. Data Preprocessing

- Handled missing customer information.
- Removed duplicate records.
- Filtered cancelled transactions.
- Removed invalid transactions.
- Created revenue and invoice-month features.

### 2. Customer Segmentation

RFM analysis was performed using three customer behavioral metrics:

| Metric | Description |
|---|---|
| Recency | How recently a customer made a purchase |
| Frequency | How frequently a customer purchased |
| Monetary | Total monetary value of customer purchases |

K-Means clustering was applied to the processed RFM features to identify customer groups.

### 3. Product Recommendations

A product recommendation system was developed using:

- Customer-product interaction data.
- Product similarity analysis.
- Nearest Neighbors algorithm.
- Similarity-based product recommendations.

## Model Results

### Customer Segmentation

| Metric | Result |
|---|---:|
| Customers analyzed | 4,338 |
| Customer features | 3 (RFM) |
| Selected clusters | 4 |
| Silhouette Score | 0.3329 |

### Product Recommendation

| Metric | Result |
|---|---:|
| Products available | 3,665 |
| Recommendation algorithm | Nearest Neighbors |
| Recommendations per query | 5 |

## Technology Stack

- **Programming:** Python
- **Data Analysis:** Pandas, NumPy
- **Data Visualization:** Matplotlib, Seaborn
- **Machine Learning:** Scikit-learn
- **Clustering:** K-Means
- **Recommendation System:** Nearest Neighbors
- **Dashboard:** Streamlit
- **Model Storage:** Pickle / Joblib
- **Version Control:** Git and GitHub

## Project Structure

```text
E_commerce/
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── components/
│   ├── __init__.py
│   ├── charts.py
│   └── ui.py
│
├── services/
│   ├── __init__.py
│   └── ml_integration.py
│
├── views/
│   ├── __init__.py
│   ├── analytics.py
│   ├── model_insights.py
│   ├── overview.py
│   ├── recommendations.py
│   └── segmentation.py
│
└── Shopper_Spectrum/
    ├── models/
    │   ├── kmeans_model.pkl
    │   ├── rfm_config.json
    │   ├── rfm_scaler.pkl
    │   └── segment_mapping.json
    │
    └── outputs/
        ├── cleaning_report.csv
        ├── cluster_evaluation.csv
        ├── cluster_profiles.csv
        ├── product_recommendations.csv
        ├── product_similarity.csv
        └── plots/
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/KartikPrasad05/Customer-Segmentation-and-Product-Recommendations-in-E-Commerce.git
```

### 2. Navigate to the Project Directory

```bash
cd Customer-Segmentation-and-Product-Recommendations-in-E-Commerce
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Streamlit Application

```bash
streamlit run app.py
```

**Important:** The original dataset and customer-level recommendation artifacts are intentionally excluded from this public repository. The complete recommendation functionality requires the corresponding data and generated model artifacts to be made available locally. Do not upload private customer-level data or those artifacts to the public repository.

## Dashboard

The Streamlit application includes the following sections:

- Overview
- Analytics
- Customer Segmentation
- Product Recommender
- Model Insights

## Future Improvements

- Improve customer segmentation performance.
- Experiment with advanced clustering techniques.
- Explore additional recommendation algorithms.
- Add real-time recommendation capabilities.
- Deploy the application for public access.

## Author

**Kartik Prasad**

B.Tech – Computer Engineering  
Bajaj Institute of Technology, Wardha

GitHub: [KartikPrasad05](https://github.com/KartikPrasad05)

---

*Developed as a Machine Learning project focused on customer analytics and personalized product recommendations.*
