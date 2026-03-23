# NHS Data Warehouse BI Platform

**Proof-of-concept for: Data Warehouse Engineer — Buckinghamshire Healthcare NHS Trust**

A Streamlit analytics platform demonstrating NHS data warehouse capabilities: SUS/SLAM-aligned commissioning output generation, Payment by Results (PbR) data pipeline, SQL data models, and self-service BI dashboards for healthcare analytics.

## What It Demonstrates

| Feature | Relevance to Role |
|---------|------------------|
| SUS inpatient spell generation | Secondary Uses Service data warehouse outputs |
| SLAM activity monitoring | Service Level Agreement Monitoring for commissioners |
| PbR tariff pipeline | Payment by Results commissioning calculations |
| NHS commissioning summaries | NHS Commissioner-level reporting (ICB codes) |
| HRG code activity analysis | Healthcare Resource Group data modelling |
| ICD-10 diagnosis breakdown | NHS Data Standards clinical classification |

## Tech Stack

- **Python** — data warehouse ETL pipeline and PbR tariff logic
- **SQL patterns** — commissioning aggregation and monthly reporting
- **Streamlit** — self-service BI dashboard
- **Pandas** — data transformation and NHS commissioning outputs
- **Plotly** — interactive commissioning performance charts

## Run Locally

```bash
pip install -r requirements.txt
cd POC_Project
streamlit run app.py
```

## Run Tests

```bash
pytest tests/ -v
```

## Author

Pallavi Dasaraju | [GitHub](https://github.com/pallavidasaraju) | [LinkedIn](https://www.linkedin.com/in/pallavi-dasaraju-4442a73b6/)
