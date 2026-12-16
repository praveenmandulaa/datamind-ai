from pathlib import Path

import numpy as np
import pandas as pd


rng = np.random.default_rng(42)

output = Path(__file__).resolve().parent.parent / "sample-data"

output.mkdir(parents=True, exist_ok=True)

rows = 1000

sales = pd.DataFrame({
    "order_id": np.arange(1, rows + 1),

    "order_date": pd.date_range(
        "2025-01-01",
        periods=rows,
        freq="h",
    ),

    "product": rng.choice(
        ["Laptop", "Mobile", "Monitor", "Keyboard"],
        rows,
    ),

    "region": rng.choice(
        ["North", "South", "East", "West"],
        rows,
    ),

    "quantity": rng.integers(1, 10, rows),

    "unit_price": rng.integers(500, 50000, rows),

    "customer_rating": rng.integers(1, 6, rows),
})

sales["revenue"] = (
    sales["quantity"] * sales["unit_price"]
)

sales.loc[
    rng.choice(rows, 20, replace=False),
    "customer_rating",
] = np.nan

sales.to_csv(
    output / "sales_data.csv",
    index=False,
)

sales.to_excel(
    output / "sales_data.xlsx",
    index=False,
)

customers = pd.DataFrame({
    "customer_id": np.arange(1, 501),

    "age": rng.integers(18, 70, 500),

    "monthly_spend": rng.integers(500, 20000, 500),

    "tenure_months": rng.integers(1, 72, 500),

    "support_tickets": rng.integers(0, 10, 500),

    "churn": rng.choice(
        [0, 1],
        500,
        p=[0.75, 0.25],
    ),
})

customers.to_csv(
    output / "customer_churn.csv",
    index=False,
)

print("Sample datasets generated successfully.")

for file in output.iterdir():
    print(file.name)