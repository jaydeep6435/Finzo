from fastapi import APIRouter
from typing import Dict, Any, List
from app.services.dashboard_service import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/summary", response_model=Dict[str, Any], summary="Get dashboard summary metrics from database")
def get_dashboard_summary():
    """
    Retrieve live aggregated business intelligence metrics and cross-sell KPIs from the database.
    """
    return dashboard_service.get_summary_metrics()

@router.get("/models", response_model=List[Dict[str, Any]], summary="Get real ML model benchmarks")
def get_model_benchmarks():
    """
    Retrieve verified model evaluation benchmarks from ML training outputs.
    """
    return dashboard_service.get_model_benchmarks()
