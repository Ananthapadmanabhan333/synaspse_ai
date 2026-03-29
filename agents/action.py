from data.database import SessionLocal, VendorModel, ExpenseModel, SaleModel

class ActionAgent:
    def execute(self, decisions: list, audit_agent) -> dict:
        db = SessionLocal()
        executed_actions = []
        total_impact = 0.0
        logs_to_emit = []

        try:
            for d in decisions:
                action_type = d.get('action_type', '')
                target = d.get('target', '')
                impact = float(d.get('financial_impact', 0))
                reasoning = d.get('reasoning', '')

                if "Switch Vendor" in action_type:
                    # Deactivate current
                    db.query(VendorModel).filter(VendorModel.is_active == True).update({"is_active": False})
                    # Activate new target (assume target name matches partially)
                    db.query(VendorModel).filter(VendorModel.name.ilike(f"%{target}%")).update({"is_active": True})
                    total_impact += impact
                    logs_to_emit.append(("EXECUTE_ACTION", f"Switched vendor to {target}", str(impact), reasoning))
                    executed_actions.append({"action": "Vendor Switch", "target": target, "impact": impact})

                elif "Reallocate" in action_type or "Budget" in action_type:
                    # Adjust expenses (mock effect)
                    expenses = db.query(ExpenseModel).filter(ExpenseModel.category == target).all()
                    for exp in expenses:
                        exp.amount *= 0.8
                    total_impact += impact
                    logs_to_emit.append(("EXECUTE_ACTION", f"Reallocated budget for {target}", str(impact), reasoning))
                    executed_actions.append({"action": "Budget Reallocation", "target": target, "impact": impact})

                elif "Sales" in action_type or "Recovery" in action_type:
                    # Increase conversion
                    sales = db.query(SaleModel).filter(SaleModel.pipeline_stage.ilike(f"%{target}%")).all()
                    for sale in sales:
                        sale.conversion_rate *= 1.5
                    total_impact += impact
                    logs_to_emit.append(("EXECUTE_ACTION", f"Triggered sales recovery for {target}", str(impact), reasoning))
                    executed_actions.append({"action": "Sales Recovery", "target": target, "impact": impact})

            db.commit()
        finally:
            db.close()

        # Emit audit logs after the transaction has fully closed to prevent SQLite locking
        for l in logs_to_emit:
            audit_agent.log(l[0], l[1], impact=l[2], reason=l[3])

        return {"actions": executed_actions, "total_impact": total_impact}
