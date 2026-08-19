import os
import sys
import csv
import json
import logging
from datetime import datetime

# Adjust Python path to import app modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database.connection import engine, SessionLocal, Base
from app.database.models import Customer360Model, ProductModel, RecommendationModel, CampaignHistoryModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("seed_db")

CHUNK_SIZE = 5000

def seed_database():
    logger.info("Initializing database tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # 1. Seed Products Catalog
        if db.query(ProductModel).count() == 0:
            logger.info("Seeding products table from Data/product_catalog.csv...")
            prod_csv = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Data", "product_catalog.csv"))
            with open(prod_csv, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                prod_dicts = []
                for row in reader:
                    prod_dicts.append({
                        "product_id": row["product_id"],
                        "product_name": row["product_name"],
                        "category": row.get("category"),
                        "short_description": row.get("short_description"),
                        "key_benefits": row.get("key_benefits"),
                        "target_customer_type": row.get("target_customer_type"),
                        "min_age": int(row["min_age"]) if row.get("min_age") else None,
                        "max_age": int(row["max_age"]) if row.get("max_age") else None,
                        "min_income": float(row["min_income"]) if row.get("min_income") else None,
                        "min_credit_score": float(row["min_credit_score"]) if row.get("min_credit_score") else None,
                        "min_balance": float(row["min_balance"]) if row.get("min_balance") else None,
                        "eligibility_notes": row.get("eligibility_notes"),
                        "risk_level": row.get("risk_level"),
                        "minimum_investment": float(row["minimum_investment"]) if row.get("minimum_investment") else None,
                        "minimum_loan_amount": float(row["minimum_loan_amount"]) if row.get("minimum_loan_amount") else None,
                        "maximum_loan_amount": float(row["maximum_loan_amount"]) if row.get("maximum_loan_amount") else None,
                        "available_channels": row.get("available_channels"),
                        "recommended_tone": row.get("recommended_tone"),
                        "offer_types": row.get("offer_types"),
                        "cta": row.get("cta"),
                        "product_type": row.get("product_type"),
                        "income_segment": row.get("income_segment"),
                        "age_segment": row.get("age_segment"),
                        "product_priority_score": float(row["product_priority_score"]) if row.get("product_priority_score") else None,
                    })
            db.bulk_insert_mappings(ProductModel, prod_dicts)
            db.commit()
            logger.info(f"Successfully seeded {len(prod_dicts)} products.")
        else:
            logger.info("Products table already seeded.")

        # 2. Seed Customer 360 Dataset
        if db.query(Customer360Model).count() == 0:
            logger.info("Seeding customer_360 table from Data/customer360.csv...")
            cust_csv = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Data", "customer360.csv"))
            with open(cust_csv, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                chunk = []
                count = 0
                for row in reader:
                    # Deriving segment and existing products
                    existing = ["premium_savings_account"]
                    if row.get("has_credit_card") and float(row["has_credit_card"]) > 0:
                        existing.append("everyday_credit_card")
                    if row.get("has_personal_loan") and float(row["has_personal_loan"]) > 0:
                        existing.append("quick_personal_loan")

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
            logger.info(f"Successfully seeded {count} customer_360 records.")
        else:
            logger.info("Customer_360 table already seeded.")

        # 3. Seed ML Recommendations Dataset
        if db.query(RecommendationModel).count() == 0:
            logger.info("Seeding recommendations table from ML-Model outputs...")
            json_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "ML-Model", "ML", "data", "output", "customer_recommendations.json"))
            with open(json_path, "r", encoding="utf-8") as f:
                content = f.read().lstrip('-').strip()
                recs_json = json.loads(content)

            chunk = []
            count = 0
            for cid, entry in recs_json.items():
                cluster_id = entry.get("segment", 0)
                for item in entry.get("recommendations", []):
                    chunk.append({
                        "customer_id": cid,
                        "product_id": item["product_id"],
                        "product_name": item.get("product_name"),
                        "rank": int(item["rank"]),
                        "propensity_score": float(item["propensity"]),
                        "threshold": float(item["threshold"]),
                        "model_used": item["model"],
                        "cluster_id": cluster_id,
                        "eligibility_status": "ELIGIBLE",
                        "already_owned": False,
                        "recommendation_reason": json.dumps({"type": "high_propensity", "probability": float(item["propensity"]), "threshold": float(item["threshold"])}),
                        "created_at": datetime.utcnow()
                    })
                    if len(chunk) >= CHUNK_SIZE:
                        db.bulk_insert_mappings(RecommendationModel, chunk)
                        db.commit()
                        count += len(chunk)
                        chunk = []
            if chunk:
                db.bulk_insert_mappings(RecommendationModel, chunk)
                db.commit()
                count += len(chunk)
            logger.info(f"Successfully seeded {count} recommendation records.")
        else:
            logger.info("Recommendations table already seeded.")

        # 4. Seed Historical Campaigns
        if db.query(CampaignHistoryModel).count() == 0:
            logger.info("Seeding campaign_history table from Data/campaign_history_.csv...")
            camp_csv = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "Data", "campaign_history_.csv"))
            with open(camp_csv, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                chunk = []
                count = 0
                for row in reader:
                    chunk.append({
                        "campaign_id": row["campaign_id"],
                        "customer_id": row["customer_id"],
                        "product_id": row["product_id"],
                        "channel": "Email" if row.get("channel_Email") == "1" else "SMS" if row.get("channel_SMS") == "1" else "App Push",
                        "tone": "friendly",
                        "subject": f"Special Offer for {row['product_id']}",
                        "message": f"Explore our exclusive benefits for {row['product_id']}.",
                        "reason": "Historical campaign record",
                        "status": "sent",
                        "created_at": datetime.utcnow(),
                        "sent_at": datetime.utcnow(),
                        "converted": int(row.get("converted", 0))
                    })
                    if len(chunk) >= CHUNK_SIZE * 2:
                        db.bulk_insert_mappings(CampaignHistoryModel, chunk)
                        db.commit()
                        count += len(chunk)
                        chunk = []
                if chunk:
                    db.bulk_insert_mappings(CampaignHistoryModel, chunk)
                    db.commit()
                    count += len(chunk)
            logger.info(f"Successfully seeded {count} historical campaign records.")
        else:
            logger.info("Campaign history table already seeded.")

    except Exception as e:
        db.rollback()
        logger.error(f"Seeding failed: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
