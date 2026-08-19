import os
import csv
import logging
from typing import Dict, Any, List
from sqlalchemy import func
from app.database.connection import SessionLocal
from app.database.models import Customer360Model, ProductModel, RecommendationModel, CampaignHistoryModel, DeliveryRecordModel

logger = logging.getLogger("dashboard_service")

class DashboardService:
    """
    Service for calculating high-level dashboard metrics for the platform
    by querying the database and ML model evaluation outputs directly.
    """
    def get_summary_metrics(self) -> Dict[str, Any]:
        db = SessionLocal()
        try:
            total_customers = db.query(Customer360Model).count()
            total_products = db.query(ProductModel).count()
            total_recommendations = db.query(RecommendationModel).count()
            total_campaigns = db.query(CampaignHistoryModel).count()
            total_deliveries = db.query(DeliveryRecordModel).count()

            # Segments breakdown
            segment_rows = db.query(
                Customer360Model.segment, func.count(Customer360Model.customer_id)
            ).group_by(Customer360Model.segment).all()

            segments_data = [
                {"name": s[0] or "Unassigned", "count": s[1]}
                for s in segment_rows if s[0]
            ]

            # Top recommended products breakdown
            top_rec_rows = db.query(
                RecommendationModel.product_name, func.count(RecommendationModel.id)
            ).group_by(RecommendationModel.product_name).order_by(func.count(RecommendationModel.id).desc()).limit(5).all()

            top_products = [
                {"product": r[0] or "Product", "opportunities": r[1]}
                for r in top_rec_rows if r[0]
            ]

            return {
                "total_customers": total_customers,
                "total_products": total_products,
                "total_recommendations": total_recommendations,
                "total_campaigns": total_campaigns,
                "total_deliveries": total_deliveries,
                "high_value_customers": total_recommendations,
                "cross_sell_opportunities": total_recommendations,
                "segments": len(segments_data),
                "segments_breakdown": segments_data,
                "top_products": top_products,
            }
        except Exception as ex:
            logger.error(f"Error querying dashboard metrics: {ex}")
            return {
                "total_customers": 0,
                "total_products": 0,
                "total_recommendations": 0,
                "total_campaigns": 0,
                "total_deliveries": 0,
                "high_value_customers": 0,
                "cross_sell_opportunities": 0,
                "segments": 0,
                "segments_breakdown": [],
                "top_products": [],
            }
        finally:
            db.close()

    def get_model_benchmarks(self) -> List[Dict[str, Any]]:
        """
        Reads actual ML evaluation metrics from best_model_per_product.csv.
        """
        csv_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "ML-Model", "ML", "data", "output", "best_model_per_product.csv")
        )
        if not os.path.exists(csv_path):
            csv_path = os.path.abspath(
                os.path.join(os.path.dirname(__file__), "..", "..", "ML-Model", "ML", "data", "output", "best_model_per_product.csv")
            )

        if not os.path.exists(csv_path):
            return []

        results = []
        try:
            with open(csv_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    results.append({
                        "product_id": row.get("product_id"),
                        "product_name": row.get("product_name"),
                        "best_model": row.get("best_model"),
                        "validation_roc_auc": float(row.get("validation_roc_auc", 0)),
                        "validation_f1": float(row.get("validation_f1", 0)),
                        "validation_precision": float(row.get("validation_precision", 0)),
                        "validation_recall": float(row.get("validation_recall", 0)),
                        "test_roc_auc": float(row.get("test_roc_auc", 0)),
                        "selection_reason": row.get("selection_reason", ""),
                    })
        except Exception as ex:
            logger.error(f"Error reading model benchmarks: {ex}")
        return results

dashboard_service = DashboardService()
