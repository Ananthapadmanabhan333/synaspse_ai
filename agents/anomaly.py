class AnomalyAgent:
    def __init__(self):
        pass

    def detect_anomalies(self, data: dict):
        anomalies = []
        df_expenses = data["expenses"]
        df_vendors = data["vendors"]
        df_sales = data["sales"]

        # Cost leakage check
        jan_cost = df_expenses[(df_expenses["month"] == "January") & (df_expenses["category"] == "Logistics")]["amount"].sum()
        feb_cost = df_expenses[(df_expenses["month"] == "February") & (df_expenses["category"] == "Logistics")]["amount"].sum()
        if feb_cost > jan_cost:
            anomalies.append({
                "type": "Cost Leakage",
                "severity": "High",
                "description": f"Logistics expenses spiked from ₹{jan_cost} in January to ₹{feb_cost} in February."
            })

        # Vendor inefficiency
        active_vendor = df_vendors[df_vendors["is_active"] == 1].iloc[0]
        cheaper_vendors = df_vendors[(df_vendors["is_active"] == 0) & (df_vendors["price"] < active_vendor["price"]) & (df_vendors["reliability"] >= active_vendor["reliability"])]
        
        if not cheaper_vendors.empty:
            alt_vendor = cheaper_vendors.iloc[0]
            loss = active_vendor["price"] - alt_vendor["price"]
            anomalies.append({
                "type": "Vendor Inefficiency",
                "severity": "Medium",
                "description": f"Active vendor '{active_vendor['name']}' costs ₹{active_vendor['price']}. Alternative vendor '{alt_vendor['name']}' offers same reliability at ₹{alt_vendor['price']}. Potential loss: ₹{loss}."
            })

        # Revenue drops
        poor_sales = df_sales[df_sales["conversion_rate"] < 0.10]
        for _, row in poor_sales.iterrows():
            anomalies.append({
                "type": "Revenue Drop",
                "severity": "High",
                "description": f"Pipeline stage '{row['pipeline_stage']}' has a critical conversion rate of {row['conversion_rate']*100}%."
            })

        return anomalies
