from data.database import SessionLocal, ExpenseModel, VendorModel
from sqlalchemy import func

class SelfHealingAgent:
    def detect_and_heal(self, audit_agent) -> list:
        db = SessionLocal()
        healed_issues = []
        logs_to_emit = []

        try:
            # 1. Budget Overflow Check (> 80,000 in any category)
            # Using SQLAlchemy ORM for group by
            overflows = db.query(ExpenseModel.category, func.sum(ExpenseModel.amount).label('total'))\
                .group_by(ExpenseModel.category)\
                .having(func.sum(ExpenseModel.amount) > 80000).all()
                
            for cat, amount in overflows:
                # Self-Heal: Auto-trim 20% to prevent overflow
                expenses = db.query(ExpenseModel).filter(ExpenseModel.category == cat).all()
                for exp in expenses:
                    exp.amount *= 0.8
                reason = f"{cat} exceeded safe budget threshold (Total: {amount}). Auto-trim applied."
                logs_to_emit.append(("SELF_HEAL", f"Trimmed budget for {cat}", "20% Reduction", reason))
                healed_issues.append({"issue": "Budget Overflow", "target": cat, "action": "Auto-trim"})

            # 2. Delay Failure (Vendor Delivery time > 3 days)
            delayed = db.query(VendorModel).filter(VendorModel.is_active == True, VendorModel.delivery_time > 3).all()
            for vendor in delayed:
                # Self-Heal: Force expedite routing
                vendor.delivery_time = 1
                reason = f"Vendor {vendor.name} showed critical delay. Applied fast-track routing."
                logs_to_emit.append(("SELF_HEAL", f"Fast-tracked {vendor.name}", "Delivery time normalized", reason))
                healed_issues.append({"issue": "Delivery Delay", "target": vendor.name, "action": "Fast-tracked"})

            db.commit()
        finally:
            db.close()
            
        for l in logs_to_emit:
            audit_agent.log(l[0], l[1], impact=l[2], reason=l[3])

        return healed_issues
