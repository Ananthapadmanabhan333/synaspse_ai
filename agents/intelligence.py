import pandas as pd
from data.database import fetch_all

class IntelligenceAgent:
    def __init__(self):
        pass

    def ingest_data(self):
        # Fetching data and structuring as Pandas DataFrames
        vendors_raw = fetch_all("vendors")
        expenses_raw = fetch_all("expenses")
        sales_raw = fetch_all("sales")

        df_vendors = pd.DataFrame(vendors_raw) if vendors_raw else pd.DataFrame(columns=["id", "name", "price", "reliability", "delivery_time", "is_active"])
        df_expenses = pd.DataFrame(expenses_raw) if expenses_raw else pd.DataFrame(columns=["id", "month", "category", "amount"])
        df_sales = pd.DataFrame(sales_raw) if sales_raw else pd.DataFrame(columns=["id", "pipeline_stage", "expected_revenue", "conversion_rate"])

        return {
            "vendors": df_vendors,
            "expenses": df_expenses,
            "sales": df_sales
        }
