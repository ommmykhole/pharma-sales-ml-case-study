import os
import json
import duckdb
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "openai/gpt-oss-120b"
CSV_PATH = "pharma_sales.csv"

SCHEMA_INFO = """
Table name: pharma_sales
Columns:
- month (VARCHAR): 'YYYY-MM' from '2024-01' to '2025-12' ONLY (no 2023 or 2026 data)
- region (VARCHAR): 'North', 'South', 'East', 'West'
- drug (VARCHAR): 'Paracetamol 500', 'Ibuprofen 400', 'Amoxicillin 500', 'Azithromycin 250', 'Metformin 500', 'Glimepiride 2', 'Atorvastatin 10', 'Amlodipine 5'
- therapy_class (VARCHAR): 'Analgesic', 'Antibiotic', 'Antidiabetic', 'Cardiac'
- units_sold (INTEGER): Units sold in the month
- unit_price_inr (DOUBLE): Price per unit in INR
- revenue_inr (DOUBLE): units_sold * unit_price_inr
- stock_on_hand (INTEGER): Units in stock at month end
- returns_units (INTEGER): Units returned in the month

Definitions:
- Q3 2025 means month IN ('2025-07', '2025-08', '2025-09').
- Return rate = SUM(returns_units) * 100.0 / SUM(units_sold).
- Stock cover (months) = SUM(stock_on_hand) * 1.0 / SUM(units_sold).
- YoY revenue growth (%) = (rev_2025 - rev_2024) * 100.0 / rev_2024.
- Note: There is NO patient data, NO prescription count, and NO data outside 2024-01 to 2025-12.
"""


def ask(question: str) -> dict:
    # 1. Ask LLM to check answerability and generate DuckDB SQL
    sql_prompt = f"""
You are a strict data analyst. Given the schema below, decide if the user's question can be answered ONLY from `pharma_sales`.
{SCHEMA_INFO}

Rules:
- If the question asks for data not in the table (e.g., patient counts, prescriptions, years outside 2024-2025, profit/cost), set "answerable": false, "sql": null, and explain what is missing in "missing_reason".
- Otherwise, set "answerable": true and write a single valid DuckDB SELECT query in "sql".
- Return ONLY a JSON object with keys: "answerable" (bool), "sql" (string or null), "missing_reason" (string or null).

Question: {question}
"""
    plan_resp = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": sql_prompt}],
    )
    plan = json.loads(plan_resp.choices[0].message.content)

    if not plan.get("answerable") or not plan.get("sql"):
        reason = plan.get("missing_reason", "Required data is not available in pharma_sales.csv.")
        return {
            "answer": f"Cannot answer from the available data. {reason}",
            "evidence": {"sql": None, "reason": reason},
            "answerable": False,
        }

    # 2. Execute SQL on real CSV via DuckDB
    sql_query = plan["sql"]
    con = duckdb.connect()
    con.execute(f"CREATE VIEW pharma_sales AS SELECT * FROM read_csv_auto('{CSV_PATH}')")
    result_df = con.execute(sql_query).fetchdf()
    con.close()

    records = result_df.to_dict(orient="records")

    # 3. Turn real query output into a short manager-friendly sentence
    ans_prompt = f"""
Write a single short, clear sentence for a business manager answering the question using ONLY the exact numbers from the SQL result below. Format INR with ₹ and commas, percentages to 2 decimal places.

Question: {question}
SQL Result: {json.dumps(records, default=str)}
"""
    ans_resp = client.chat.completions.create(
        model=MODEL,
        temperature=0,
        messages=[{"role": "user", "content": ans_prompt}],
    )
    answer_text = ans_resp.choices[0].message.content.strip()

    return {
        "answer": answer_text,
        "evidence": {"sql": sql_query, "data": records},
        "answerable": True,
    }


if __name__ == "__main__":
    questions = [
        "Which region had the highest revenue in Q3 2025, and how much was it?",
        "What were the top 3 drugs by units sold in 2025?",
        "How much did total revenue grow in 2025 compared with 2024?",
        "Which therapy class had the highest return rate in 2025?",
        "What share of 2025 revenue came from each therapy class?",
        "Which drug had the lowest stock cover in December 2025?",
        "How many patients were prescribed Metformin in 2025?",
        "What was Paracetamol revenue in the West region in 2023?",
    ]

    for i, q in enumerate(questions, 1):
        print(f"\n--- Q{i}: {q} ---")
        res = ask(q)
        print(json.dumps(res, indent=2, ensure_ascii=False))


while True:
        user_q = input("\nAsk a question (or type 'exit'): ")
        if user_q.lower() == "exit":
            break
        print(json.dumps(ask(user_q), indent=2, ensure_ascii=False))