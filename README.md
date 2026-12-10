# E-Commerce Customer Analytics Pipeline

[![Automated checks](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/amirnasresfahani01/ecommerce-customer-analytics/actions/workflows/tests.yml)

### Hadoop • Apache Spark • MongoDB • RFM Customer Segmentation

---

## Project Overview

This project presents a complete Big Data analytics pipeline using the Online Retail Dataset.

The objective is to analyze customer purchasing behavior, identify valuable customers, generate business insights, and demonstrate practical applications of modern Big Data technologies.

The project integrates:

* Data Cleaning and Preprocessing
* Exploratory Data Analysis (EDA)
* Customer Segmentation using RFM Analysis
* Hadoop MapReduce
* Apache Spark (PySpark)
* MongoDB
* Docker Containerization
* Business Intelligence and Visualization

---

## Technologies Used

| Technology       | Purpose                         |
| ---------------- | ------------------------------- |
| Python           | Data Processing                 |
| Pandas           | Data Cleaning & Analysis        |
| NumPy            | Numerical Computation           |
| Matplotlib       | Data Visualization              |
| Jupyter Notebook | Interactive Analysis            |
| Hadoop MapReduce | Distributed Revenue Aggregation |
| Apache Spark     | Large-Scale Data Processing     |
| MongoDB          | NoSQL Data Storage              |
| Docker           | MongoDB Containerization        |
| Ubuntu Linux     | Development Environment         |

---

## Dataset

**Dataset:** Online Retail Dataset

[Dataset provenance and attribution](docs/data-provenance.md) — source data rights are separate from software licensing.

**Description:**

A transactional dataset containing purchases made by a UK-based online retail company between December 2010 and December 2011.

### Original Dataset

* Records: 541,909

### After Cleaning

* Historical notebook output: 397,884 records
* Current reproducible Python pipeline: 392,692 accepted records (different explicit filtering rules)

### Data Cleaning Steps

* Removed missing CustomerID values
* Removed cancelled orders (InvoiceNo beginning with "C")
* Removed negative quantities
* Removed invalid prices
* Removed duplicate records
* Generated revenue-related features

---

## Installation

Clone the repository:

```bash
git clone https://github.com/amirnasresfahani01/ecommerce-customer-analytics.git

cd ecommerce-customer-analytics
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment:

### Linux / Ubuntu

```bash
source venv/bin/activate
```

### Windows

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Project Structure

```
ecommerce-customer-analytics/

├── data/
│   ├── raw/
│   │   └── online_retail.csv
│   │
│   └── processed/
│       ├── cleaned_online_retail.csv
│       ├── country_revenue.csv
│       └── top_customers.csv
│
├── hadoop/
│   └── country-revenue/
│       ├── country_revenue_mapreduce.csv
│       ├── country_revenue_mapreduce.txt
│       ├── mapper.py
│       └── reducer.py
│
├── images/
│   ├── project_structure.png
│   ├── spark_environment_setup.png
│   ├── hdfs_upload_verification.png
│   ├── hadoop_mapreduce_country_revenue.png
│   ├── spark_country_revenue_analysis.png
│   ├── mongodb_container_running.png
│   ├── mongodb_insert_and_query.png
│   ├── top_10_countries_by_revenue.png
│   ├── top_10_products_by_revenue.png
│   ├── customer_segment_distribution.png
│   ├── revenue_by_customer_segment.png
│   └── average_customer_value_by_segment.png
│
├── mongodb/
│   └── sales.json
│
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_exploratory_data_analysis.ipynb
│   ├── 03_customer_segmentation.ipynb
│   └── 04_dashboard_and_summary.ipynb
│
├── reports/
│   ├── 01_data_cleaning.pdf
│   ├── 02_exploratory_data_analysis.pdf
│   ├── 03_customer_segmentation.pdf
│   └── 04_dashboard_and_summary.pdf
│
├── spark/
│   ├── pyspark_analysis.py
│   └── output_country_revenue/
│
├── README.md
├── LICENSE
├── requirements.txt
└── .gitignore
```
---

# Screenshots

## Project Structure

![Project Structure](images/project_structure.png)

## Spark Environment Setup

![Spark Environment](images/spark_environment_setup.png)

## HDFS Data Upload and Verification

![HDFS Upload](images/hdfs_upload_verification.png)

## Run the retail pipeline

From the repository root with Python 3.11 or later:

```bash
python -B -m retail_pipeline --output-dir outputs/retail
python -B -m unittest discover -s tests -v
```

The pipeline reads the checked-in raw CSV by default. It excludes rows with
missing customer IDs, cancellations, nonpositive sales, and invalid fields.
It removes exact duplicate accepted records across the original retail
columns. The summary records the count for each reason. Revenue is represented
as integer thousandths of the source currency throughout aggregation.

The new output directory contains accepted sales facts, country revenue,
customer RFM metrics and scores, segment counts, and a summary JSON. Keep
customer-level files local. Choose a new output directory for each run.

Recency uses the day after the last accepted sale as a fixed snapshot for the
input. Frequency counts distinct invoices, and monetary value sums accepted
revenue. Tie-aware percentile scores feed the documented segment labels.
The original notebooks use a separate scoring implementation.

A full run on the checked-in input accepted 392,692 of 541,909 rows and
reported 37 countries and 4,338 customers. The summary records the filtering
breakdown. These figures describe this pipeline's explicit rules.

To check Spark parity, use Java 17 and install the repository's Spark version
in your Python environment:

```bash
python -m pip install pyspark==3.5.1
python -B -m retail_pipeline --output-dir outputs/retail-spark --verify-spark
```

Spark and Python compare country totals and each customer's last purchase
date, distinct invoice count, and monetary total over identical accepted
facts. This validates aggregation parity. Cleaning and segment scoring are
performed by the Python pipeline.

## Hadoop MapReduce Revenue Aggregation

![Hadoop MapReduce](images/hadoop_mapreduce_country_revenue.png)

## Apache Spark Revenue Analysis

![Spark Analysis](images/spark_country_revenue_analysis.png)

## MongoDB Docker Container

![MongoDB Container](images/mongodb_container_running.png)

## MongoDB Queries

![MongoDB Query](images/mongodb_insert_and_query.png)

---

# Verified pipeline dashboard

![Verified retail pipeline dashboard](images/verified-retail-dashboard.svg)

[Read the verified aggregate report](docs/verified-retail-dashboard.md) for CI evidence, filtering counts and limitations.

# Historical notebook dashboard visualizations

The following figures use the historical notebook workflow, not the current verified pipeline snapshot.

## Top 10 Countries by Revenue

![Top Countries](images/top_10_countries_by_revenue.png)

## Top 10 Products by Revenue

![Top Products](images/top_10_products_by_revenue.png)

## Customer Segment Distribution

![Customer Segment Distribution](images/customer_segment_distribution.png)

## Revenue by Customer Segment

![Revenue by Customer Segment](images/revenue_by_customer_segment.png)

## Average Customer Value by Segment

![Average Customer Value by Segment](images/average_customer_value_by_segment.png)

---

# Phase 1 — Data Cleaning

The raw dataset contained multiple inconsistencies and quality issues.

### Cleaning Tasks

* Missing value detection
* CustomerID validation
* Cancelled invoice removal
* Negative quantity removal
* Invalid price removal
* Duplicate elimination

### Result

The historical notebook output contains 397,884 transactions. The current reproducible pipeline accepts 392,692 rows under its documented validation and deduplication rules; these outputs are not interchangeable.

---

# Phase 2 — Exploratory Data Analysis (EDA)

Several exploratory analyses were conducted.

## Revenue Calculation

```text
Revenue = Quantity × UnitPrice
```

## Main Analyses

* Revenue distribution analysis
* Country-level revenue analysis
* Product-level revenue analysis
* Customer purchasing behavior analysis
* Sales performance evaluation

### Key Finding

The United Kingdom generated the highest total revenue among all countries.

---

# Phase 3 — Customer Segmentation (RFM Analysis)

RFM Analysis was implemented to identify valuable customer groups.

## Recency

Measures how recently a customer made a purchase.

## Frequency

Measures how often a customer purchased.

## Monetary

Measures total customer spending.

### Customer Segments

* Champions
* Loyal Customers
* Potential Loyalists
* At Risk Customers
* Lost Customers

### Business Value

RFM segmentation enables targeted marketing strategies, customer retention initiatives, and improved customer relationship management.

---

# Phase 4 — Hadoop MapReduce

### Objective

Calculate total revenue generated by each country using distributed processing.

## Mapper

Input:

```text
Country → Revenue
```

Example:

```text
United Kingdom 15.30
Germany 20.34
France 22.00
```

## Reducer

Aggregates revenues by country.

Output:

```text
Australia   137077.27
Belgium      40910.96
Canada        3666.38
Denmark      18768.14
```

### Purpose

Demonstrates distributed aggregation using Hadoop Streaming.

---

# Phase 5 — Apache Spark

Apache Spark was used to perform scalable country-level revenue analysis.

### Processing Steps

* Load dataset
* Filter invalid records
* Create Revenue column
* Group data by Country
* Calculate total revenue
* Export aggregated results

### Top Countries by Revenue

| Rank | Country        |
| ---- | -------------- |
| 1    | United Kingdom |
| 2    | Netherlands    |
| 3    | EIRE           |
| 4    | Germany        |
| 5    | France         |

### Example Output

```text
United Kingdom   7308391.55
Netherlands       285446.34
EIRE              265545.90
Germany           228867.14
France            209024.05
```

---

# Phase 6 — MongoDB

MongoDB was deployed using Docker and used to store analytical results.

## Container Deployment (historical local demonstration)

The original demonstration used MongoDB 4.4. This image tag is retained here for historical context, not recommended for a new production deployment. For new environments, choose a supported MongoDB version after checking compatibility.

For a disposable local-only demonstration with non-sensitive sample data, bind the published port to the loopback interface:

```bash
docker run -d \
--name mongo-ecommerce \
-p 127.0.0.1:27017:27017 \
mongo:4.4
```

This example does not configure database authentication or TLS. Do not expose it to other hosts or use it for production or sensitive data. Use a current Docker installation and verify the host's network configuration; loopback binding is not a substitute for access controls. The verified Python retail pipeline above does not require MongoDB.

## Example Document

```json
{
  "country": "United Kingdom",
  "revenue": 7308391.55
}
```

## Operations Performed

Insert Data:

```javascript
db.sales.insertMany(...)
```

Retrieve Data:

```javascript
db.sales.find()
```

Count Documents:

```javascript
db.sales.count()
```

Filter High-Revenue Countries:

```javascript
db.sales.find({
  revenue: { $gt: 200000 }
})
```

### Purpose

Demonstrates storage and querying of analytical results in a NoSQL database.

---

# Business Insights

### Insight 1

The United Kingdom dominates overall revenue generation.

### Insight 2

A small number of countries contribute a significant portion of total revenue.

### Insight 3

Top-performing products account for a substantial share of sales.

### Insight 4

Customer segmentation reveals clear differences in customer value and purchasing behavior.

### Insight 5

Revenue by customer segment helps identify the most profitable customer groups.

### Insight 6

Average customer value by segment supports marketing and retention strategies.

---

# Big Data Components Demonstrated

| Component                 | Implemented |
| ------------------------- | ----------- |
| Data Cleaning             | Yes         |
| Exploratory Data Analysis | Yes         |
| Customer Segmentation     | Yes         |
| Hadoop HDFS               | Yes         |
| Hadoop MapReduce          | Yes         |
| Apache Spark              | Yes         |
| MongoDB                   | Yes         |
| Docker                    | Yes         |
| Dashboard Visualizations  | Yes         |
| Business Insights         | Yes         |

---

# Project Achievements

✔ Evaluated 541,909 source transactions; the current pipeline accepted 392,692

✔ Performed exploratory data analysis and customer segmentation

✔ Implemented Hadoop HDFS for distributed storage

✔ Implemented Hadoop MapReduce for distributed aggregation

✔ Developed Apache Spark analytics workflows

✔ Deployed MongoDB using Docker containers

✔ Built dashboard visualizations for business intelligence

✔ Generated actionable business insights

✔ Created a complete end-to-end Big Data analytics pipeline

---

# Results Summary

This project successfully demonstrates a complete Big Data workflow from raw transactional data to business insights.

By integrating Hadoop, Apache Spark, MongoDB, Docker, and advanced customer analytics techniques, the project showcases how modern Big Data technologies can be used to process, analyze, store, and visualize large-scale e-commerce data efficiently.

---

## Author

Amir Nasr Esfahani

June 2026

## Run the country-revenue job locally

From the repository root in a POSIX-compatible shell:

```bash
python hadoop/country-revenue/mapper.py < data/processed/cleaned_online_retail.csv   | LC_ALL=C sort   | python hadoop/country-revenue/reducer.py
```

The mapper accepts the repository's cleaned CSV column order with or without a
header, so headerless Hadoop Streaming partitions retain their first row. It
counts malformed records on stderr. The reducer expects country-sorted mapper
output and aggregates decimal amounts. In Hadoop, prepare line-oriented input
without line breaks inside CSV fields before distributing input splits.

Run the local synthetic regression checks with
`python -B -m unittest discover -s tests -v`.
