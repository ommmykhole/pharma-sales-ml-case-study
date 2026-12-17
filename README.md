## Pharma Sales Analytics, 3-Month Forecast & Grounded Q&A Tool

This repository contains the complete solution for the Machine Learning Engineer Intern case study analyzing 24 months (Jan 2024 – Dec 2025) of pharmaceutical distributor sales data (`pharma_sales.csv`, 768 rows).

## Repository Structure
- `generate_data.py` — Script to generate `pharma_sales.csv` (fixed seed = 42).
- `analysis_and_forecast.ipynb` — Runnable notebook covering **Part A** (Data Quality Check & KPI Framework) and **Part B** (3-Month Demand Forecast & MAPE evaluation).
- `qa_tool.py` — **Part C** grounded question-answering tool (`ask(question: str) -> dict`) powered by Groq LLM + DuckDB SQL execution.
- `client_summary.md` — **Part D** one-page executive summary for management.
- `requirements.txt` — Python dependencies.

## Setup & How to Run

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Generate the dataset:**
   ```bash
   python generate_data.py
   ```

3. **Run Parts A & B (Analysis & Forecast):**
   Open `analysis_and_forecast.ipynb` in Jupyter Lab and run all cells from top to bottom.
   - **Overall Baseline (Seasonal Naive) MAPE:** `11.30%`
   - **Overall Model (Trend + Fourier Seasonality Regression) MAPE:** `3.78%`

4. **Run Part C (Grounded Q&A Tool):**
   Create a `.env` file in the project root with your Groq API key:
   ```text
   GROQ_API_KEY=your_groq_api_key_here
   ```
   Then run:
   ```bash
   python qa_tool.py
   ```

---

## Part C: Outputs for the 8 Evaluation Questions

### Q1: Which region had the highest revenue in Q3 2025, and how much was it?
```json
{
  "answer": "North had the highest revenue in Q3 2025, at ₹2,403,447.00.",
  "evidence": {
    "sql": "SELECT region, SUM(revenue_inr) AS total_revenue FROM pharma_sales WHERE month IN ('2025-07','2025-08','2025-09') GROUP BY region ORDER BY total_revenue DESC LIMIT 1;",
    "data": [
      {
        "region": "North",
        "total_revenue": 2403447.0
      }
    ]
  },
  "answerable": true
}
```

### Q2: What were the top 3 drugs by units sold in 2025?
```json
{
  "answer": "The top three drugs by units sold in 2025 were Amlodipine 5 (1,121,199 units), Ibuprofen 400 (1,009,444 units) and Amoxicillin 500 (824,653 units).",
  "evidence": {
    "sql": "SELECT drug, SUM(units_sold) AS total_units_sold FROM pharma_sales WHERE month >= '2025-01' AND month <= '2025-12' GROUP BY drug ORDER BY total_units_sold DESC LIMIT 3;",
    "data": [
      {
        "drug": "Amlodipine 5",
        "total_units_sold": 1121199.0
      },
      {
        "drug": "Ibuprofen 400",
        "total_units_sold": 1009444.0
      },
      {
        "drug": "Amoxicillin 500",
        "total_units_sold": 824653.0
      }
    ]
  },
  "answerable": true
}
```

### Q3: How much did total revenue grow in 2025 compared with 2024?
```json
{
  "answer": "Total revenue grew by 11.52% in 2025 versus 2024.",
  "evidence": {
    "sql": "SELECT (SUM(CASE WHEN substr(month,1,4) = '2025' THEN revenue_inr END) - SUM(CASE WHEN substr(month,1,4) = '2024' THEN revenue_inr END)) * 100.0 / NULLIF(SUM(CASE WHEN substr(month,1,4) = '2024' THEN revenue_inr END), 0) AS yoy_revenue_growth_percent FROM pharma_sales;",
    "data": [
      {
        "yoy_revenue_growth_percent": 11.521296989846299
      }
    ]
  },
  "answerable": true
}
```

### Q4: Which therapy class had the highest return rate in 2025?
```json
{
  "answer": "The Cardiac therapy class had the highest return rate in 2025.",
  "evidence": {
    "sql": "SELECT therapy_class FROM pharma_sales WHERE month BETWEEN '2025-01' AND '2025-12' GROUP BY therapy_class ORDER BY (SUM(returns_units) * 100.0 / NULLIF(SUM(units_sold), 0)) DESC LIMIT 1;",
    "data": [
      {
        "therapy_class": "Cardiac"
      }
    ]
  },
  "answerable": true
}
```

### Q5: What share of 2025 revenue came from each therapy class?
```json
{
  "answer": "In 2025, Antibiotic contributed ₹16,965,027.0 (47.26%), Cardiac ₹8,555,119.5 (23.83%), Analgesic ₹5,360,141.0 (14.93%) and Antidiabetic ₹5,020,049.0 (13.98%) of revenue.",
  "evidence": {
    "sql": "SELECT therapy_class, SUM(revenue_inr) AS revenue, SUM(revenue_inr) * 100.0 / (SELECT SUM(revenue_inr) FROM pharma_sales WHERE month >= '2025-01' AND month <= '2025-12') AS revenue_share_percent FROM pharma_sales WHERE month >= '2025-01' AND month <= '2025-12' GROUP BY therapy_class ORDER BY revenue_share_percent DESC;",
    "data": [
      {
        "therapy_class": "Antibiotic",
        "revenue": 16965027.0,
        "revenue_share_percent": 47.25589967659495
      },
      {
        "therapy_class": "Cardiac",
        "revenue": 8555119.5,
        "revenue_share_percent": 23.830193067967482
      },
      {
        "therapy_class": "Analgesic",
        "revenue": 5360141.0,
        "revenue_share_percent": 14.93061492613029
      },
      {
        "therapy_class": "Antidiabetic",
        "revenue": 5020049.0,
        "revenue_share_percent": 13.983292329307275
      }
    ]
  },
  "answerable": true
}
```

### Q6: Which drug had the lowest stock cover in December 2025?
```json
{
  "answer": "The drug with the lowest stock cover in December 2025 was Glimepiride 2.",
  "evidence": {
    "sql": "SELECT drug FROM pharma_sales WHERE month = '2025-12' ORDER BY (stock_on_hand * 1.0 / NULLIF(units_sold,0)) ASC LIMIT 1;",
    "data": [
      {
        "drug": "Glimepiride 2"
      }
    ]
  },
  "answerable": true
}
```

### Q7: How many patients were prescribed Metformin in 2025?
```json
{
  "answer": "Cannot answer from the available data. The pharma_sales table contains only sales metrics (units sold, revenue, stock, returns) and does not include any patient-level or prescription count data. Therefore, the number of patients prescribed Metformin cannot be derived from this table.",
  "evidence": {
    "sql": null,
    "reason": "The pharma_sales table contains only sales metrics (units sold, revenue, stock, returns) and does not include any patient-level or prescription count data. Therefore, the number of patients prescribed Metformin cannot be derived from this table."
  },
  "answerable": false
}
```

### Q8: What was Paracetamol revenue in the West region in 2023?
```json
{
  "answer": "Cannot answer from the available data. The request asks for revenue in 2023, but the pharma_sales table only contains data from 2024-01 to 2025-12, so the needed data is unavailable.",
  "evidence": {
    "sql": null,
    "reason": "The request asks for revenue in 2023, but the pharma_sales table only contains data from 2024-01 to 2025-12, so the needed data is unavailable."
  },
  "answerable": false
}
```