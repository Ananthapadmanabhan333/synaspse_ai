import os
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, Text
from sqlalchemy.orm import declarative_base, sessionmaker

# Absolute path to the project root for reliable SQLite location
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SQLITE_URL = f"sqlite:///{os.path.join(_BASE_DIR, 'synapse.db')}"

# Use SQLite by default; switch to PostgreSQL only if DATABASE_URL env var is explicitly set
DATABASE_URL = os.environ.get("DATABASE_URL", "")

if DATABASE_URL and DATABASE_URL.startswith("postgresql"):
    try:
        _test_engine = create_engine(DATABASE_URL)
        with _test_engine.connect() as _conn:
            pass
        engine = _test_engine
        print("✅ Connected to PostgreSQL Data Warehouse.")
    except Exception:
        print("⚠️  PostgreSQL unavailable. Falling over to local SQLite database.")
        DATABASE_URL = _SQLITE_URL
        engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False, "timeout": 15})
else:
    DATABASE_URL = _SQLITE_URL
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False, "timeout": 15})
    print(f"🗄️  Using SQLite database at: {_SQLITE_URL}")

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class VendorModel(Base):
    __tablename__ = "vendors"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    price = Column(Float)
    reliability = Column(Float)
    delivery_time = Column(Integer)
    is_active = Column(Boolean, default=False)

class ExpenseModel(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    month = Column(String)
    category = Column(String)
    amount = Column(Float)

class SaleModel(Base):
    __tablename__ = "sales"
    id = Column(Integer, primary_key=True, index=True)
    pipeline_stage = Column(String)
    expected_revenue = Column(Float)
    conversion_rate = Column(Float)

class AuditLogModel(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(String)
    step = Column(String)
    details = Column(Text)
    impact = Column(String)
    reason = Column(Text)

def init_db():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Only seed if vendors table is empty (preserve state across reloads)
        if db.query(VendorModel).count() > 0:
            print("🗄️  Database already seeded — skipping reset.")
            return

        vendors = [
            VendorModel(id=1, name="VendorCore Inc (Current)", price=50000.0, reliability=0.95, delivery_time=2, is_active=True),
            VendorModel(id=2, name="OptiSupply", price=30000.0, reliability=0.96, delivery_time=2, is_active=False),
            VendorModel(id=3, name="FastTruck Logistics", price=48000.0, reliability=0.80, delivery_time=1, is_active=False),
        ]
        db.add_all(vendors)

        expenses = [
            ExpenseModel(id=1, month="January", category="Cloud Infrastructure", amount=12000.0),
            ExpenseModel(id=2, month="February", category="Cloud Infrastructure", amount=12500.0),
            ExpenseModel(id=3, month="January", category="Logistics", amount=20000.0),
            ExpenseModel(id=4, month="February", category="Logistics", amount=85000.0),  # Anomalous spike
        ]
        db.add_all(expenses)

        sales = [
            SaleModel(id=1, pipeline_stage="Lead Generation", expected_revenue=150000.0, conversion_rate=0.03),  # Pipeline drag
            SaleModel(id=2, pipeline_stage="Negotiation", expected_revenue=80000.0, conversion_rate=0.40),
        ]
        db.add_all(sales)

        db.commit()
        print("✅ Database seeded with initial enterprise data.")
    finally:
        db.close()


def reset_db():
    """Hard reset — wipes all data and re-seeds. Called by /api/reset-db."""
    db = SessionLocal()
    try:
        db.query(VendorModel).delete()
        db.query(ExpenseModel).delete()
        db.query(SaleModel).delete()
        db.query(AuditLogModel).delete()
        db.commit()
    finally:
        db.close()
    init_db()
def log_audit(timestamp: str, step: str, details: str, impact: str, reason: str):
    db = SessionLocal()
    try:
        log = AuditLogModel(timestamp=timestamp, step=step, details=details, impact=impact, reason=reason)
        db.add(log)
        db.commit()
    finally:
        db.close()

def get_active_vendor():
    db = SessionLocal()
    try:
        vendor = db.query(VendorModel).filter(VendorModel.is_active == True).first()
        if vendor:
            from .models import Vendor
            return Vendor(id=vendor.id, name=vendor.name, price=vendor.price, reliability=vendor.reliability, delivery_time=vendor.delivery_time)
        return None
    finally:
        db.close()

def fetch_all(table_name: str):
    db = SessionLocal()
    try:
        if table_name == 'vendors':
            res = db.query(VendorModel).all()
            return [{"id":r.id, "name":r.name, "price":r.price, "reliability":r.reliability, "delivery_time":r.delivery_time, "is_active":r.is_active} for r in res]
        elif table_name == 'expenses':
            res = db.query(ExpenseModel).all()
            return [{"id":r.id, "month":r.month, "category":r.category, "amount":r.amount} for r in res]
        elif table_name == 'sales':
            res = db.query(SaleModel).all()
            return [{"id":r.id, "pipeline_stage":r.pipeline_stage, "expected_revenue":r.expected_revenue, "conversion_rate":r.conversion_rate} for r in res]
        elif table_name == 'audit_logs':
            res = db.query(AuditLogModel).all()
            return [(r.id, r.timestamp, r.step, r.details, r.impact, r.reason) for r in res]
        return []
    finally:
        db.close()
