import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
drugs = {"Paracetamol 500": ("Analgesic", 2.5), "Ibuprofen 400": ("Analgesic", 4.0),
         "Amoxicillin 500": ("Antibiotic", 9.0), "Azithromycin 250": ("Antibiotic", 18.0),
         "Metformin 500": ("Antidiabetic", 3.5), "Glimepiride 2": ("Antidiabetic", 6.0),
         "Atorvastatin 10": ("Cardiac", 7.5), "Amlodipine 5": ("Cardiac", 3.0)}
regions = {"North": 1.2, "South": 1.0, "East": 0.8, "West": 1.1}
months = pd.date_range("2024-01-01", "2025-12-01", freq="MS")
rows = []
for d, (cls, price) in drugs.items():
    base = rng.integers(8000, 20000)
    for r, rf in regions.items():
        for i, m in enumerate(months):
            season = 1 + (0.25 * np.cos((m.month - 1) / 12 * 2 * np.pi) if cls == "Antibiotic" else 0)
            trend = 1 + 0.01 * i
            units = int(base * rf * season * trend * rng.normal(1, 0.08))
            rows.append({"month": m.strftime("%Y-%m"), "region": r, "drug": d, "therapy_class": cls,
                         "units_sold": units, "unit_price_inr": price,
                         "revenue_inr": round(units * price, 2),
                         "stock_on_hand": int(units * rng.uniform(0.6, 1.8)),
                         "returns_units": int(units * rng.uniform(0.005, 0.03))})
pd.DataFrame(rows).to_csv("pharma_sales.csv", index=False)
print(len(rows), "rows written to pharma_sales.csv")
