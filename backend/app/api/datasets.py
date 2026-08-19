from fastapi import APIRouter, HTTPException, status
from typing import List
from app.schemas.pipeline import DatasetInfo, DatasetExecutionMode

router = APIRouter(prefix="/datasets", tags=["Datasets"])

# Registry of available datasets
DATASETS = [
    DatasetInfo(
        dataset_id="demo",
        name="Interactive Demo Dataset",
        description="8 pre-processed demo customers with full ML pipeline output, channel routing, and safe dummy contacts for live SMS/Email dispatch.",
        rows=8,
        columns=15,
        execution_mode=DatasetExecutionMode.DEMO_SAFE,
        pipeline_ready=True,
        last_updated="2026-08-17",
    ),
    DatasetInfo(
        dataset_id="full",
        name="Full Customer Dataset",
        description="Complete customer360 dataset with 50,000+ banking customers. ML recommendations pre-computed for customers with sufficient data. Dry Run only — no live message dispatch.",
        rows=50000,
        columns=15,
        execution_mode=DatasetExecutionMode.DRY_RUN_ONLY,
        pipeline_ready=True,
        last_updated="2026-08-17",
    ),
]


@router.get("", response_model=List[DatasetInfo], summary="List available datasets")
def list_datasets():
    """List all registered datasets with metadata and execution mode classification."""
    return DATASETS


@router.get("/{dataset_id}", response_model=DatasetInfo, summary="Get dataset details")
def get_dataset(dataset_id: str):
    """Get details of a specific dataset by ID."""
    for ds in DATASETS:
        if ds.dataset_id == dataset_id:
            return ds
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Dataset '{dataset_id}' not found."
    )
