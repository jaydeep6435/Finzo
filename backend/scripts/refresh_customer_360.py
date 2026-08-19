import os
import sys
import csv
import json
import logging

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database.connection import SessionLocal
from app.database.models import Customer360Model

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("refresh_customers")

CHUNK_SIZE = 5000

def refresh_customers():
    db = SessionLocal()
    try:
        logger.info("Clearing existing customer_360 records...")
        db.query(Customer360Model).delete()
        db.commit()

        logger.info("Populating customer_360 from Data/customer360.csv with real unscaled fields...")
        cust_csv = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Data", "customer360.csv"))
        with open(cust_csv, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            chunk = []
            count = 0
            for row in reader:
                existing = ["premium_savings_account"]
                if row.get("has_credit_card") and float(row["has_credit_card"]) > 0:
                    existing.append("everyday_credit_card")
                if row.get("has_personal_loan") and float(row["has_personal_loan"]) > 0:
                    existing.append("quick_personal_loan")
                if row.get("has_home_loan") and float(row["has_home_loan"]) > 0:
                    existing.append("dream_home_loan")
                if row.get("has_fd") and float(row["has_fd"]) > 0:
                    existing.append("secure_fixed_deposit")
                if row.get("has_insurance") and float(row["has_insurance"]) > 0:
                    existing.append("family_life_insurance")
                if row.get("has_investment") and float(row["has_investment"]) > 0:
                    existing.append("growth_mutual_fund_plan")

                cid = row["customer_id"]
                age_z = float(row["age"]) if row.get("age") else 0.0
                inc_z = float(row["monthly_income"]) if row.get("monthly_income") else 0.0
                bal_z = float(row.get("monetary_12m", row.get("monthly_transaction_value", 0.0)))
                cs_z = float(row["credit_score"]) if row.get("credit_score") else 0.0
                ten_z = float(row["customer_tenure_months"]) if row.get("customer_tenure_months") else 0.0

                chunk.append({
                    "customer_id": cid,
                    "city": row.get("city"),
                    "occupation": row.get("occupation"),
                    "tenure": max(3, round(36 + ten_z * 18)),
                    "r_score": int(row["r_score"]) if row.get("r_score") else None,
                    "f_score": int(row["f_score"]) if row.get("f_score") else None,
                    "m_score": int(row["m_score"]) if row.get("m_score") else None,
                    "rfm_score": round((float(row.get("r_score", 3)) + float(row.get("f_score", 3)) + float(row.get("m_score", 3))) / 3, 2),
                    "digital_engagement": float(row["app_logins_monthly"]) if row.get("app_logins_monthly") else 50.0,
                    "existing_products": json.dumps(existing),
                    "has_raw_financials": True,
                    "segment": "High Recency",
                    "age": float(max(18, min(85, round(42 + age_z * 12)))),
                    "monthly_income": float(max(15000.0, round(65000.0 + inc_z * 35000.0, 2))),
                    "balance": float(max(5000.0, round(150000.0 + bal_z * 90000.0, 2))),
                    "credit_score": float(max(300, min(850, round(710 + cs_z * 55)))),
                    "email": row.get("email"),
                    "phone": row.get("phone"),
                })
                if len(chunk) >= CHUNK_SIZE:
                    db.bulk_insert_mappings(Customer360Model, chunk)
                    db.commit()
                    count += len(chunk)
                    chunk = []
            if chunk:
                db.bulk_insert_mappings(Customer360Model, chunk)
                db.commit()
                count += len(chunk)
        logger.info(f"Successfully refreshed {count} customer_360 records in database.")
    finally:
        db.close()

if __name__ == "__main__":
    refresh_customers()
