from fastapi import APIRouter, HTTPException, status
from app.schemas.pipeline import (
    PipelineRunRequest, PipelineRunResponse,
    PipelineStatusResponse, PipelineResultsResponse,
    PipelineMode, DatasetExecutionMode,
)
from app.services.pipeline_service import pipeline_service

router = APIRouter(prefix="/pipeline", tags=["Pipeline"])

# Dataset execution mode registry
DATASET_MODES = {
    "demo": DatasetExecutionMode.DEMO_SAFE,
    "demo_set_01": DatasetExecutionMode.DEMO_SAFE,
    "demo_set": DatasetExecutionMode.DEMO_SAFE,
    "full": DatasetExecutionMode.DRY_RUN_ONLY,
    "full_dataset_01": DatasetExecutionMode.DRY_RUN_ONLY,
    "full_database_01": DatasetExecutionMode.DRY_RUN_ONLY,
    "full_dataset": DatasetExecutionMode.DRY_RUN_ONLY,
}


@router.post("/run", response_model=PipelineRunResponse, status_code=status.HTTP_202_ACCEPTED,
             summary="Start a pipeline execution job")
def run_pipeline(request: PipelineRunRequest):
    """
    Start a new pipeline job. The pipeline runs asynchronously in the background.
    Returns immediately with a job_id for status polling.
    
    Modes:
    - LIVE_DEMO: Run full pipeline and send SMS/Email to allowlisted demo contacts only.
    - DRY_RUN: Run full pipeline, generate all outputs, but never send any messages.
    """
    # Validate dataset exists
    dataset_mode = DATASET_MODES.get(request.dataset_id)
    if dataset_mode is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown dataset_id '{request.dataset_id}'. Available: {list(DATASET_MODES.keys())}"
        )

    # Enforce execution mode safety
    if request.mode == PipelineMode.LIVE_DEMO and dataset_mode == DatasetExecutionMode.DRY_RUN_ONLY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Dataset '{request.dataset_id}' does not support LIVE_DEMO mode. Only DRY_RUN is allowed."
        )

    # Prevent duplicate concurrent runs
    if pipeline_service.is_running():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A pipeline job is already running. Please wait for it to complete."
        )

    try:
        job = pipeline_service.start_pipeline(
            dataset_id=request.dataset_id,
            mode=request.mode
        )
        return PipelineRunResponse(
            job_id=job.job_id,
            status=job.status,
            message=f"Pipeline started in {request.mode.value} mode for dataset '{request.dataset_id}'."
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/status/{job_id}", response_model=PipelineStatusResponse,
            summary="Get pipeline job status")
def get_pipeline_status(job_id: str):
    """Poll the current status and step progress of a pipeline job."""
    result = pipeline_service.get_status(job_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pipeline job '{job_id}' not found."
        )
    return result


@router.get("/results/{job_id}", response_model=PipelineResultsResponse,
            summary="Get pipeline job results")
def get_pipeline_results(job_id: str):
    """Get the final results summary of a completed pipeline job."""
    result = pipeline_service.get_results(job_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pipeline job '{job_id}' not found."
        )
    return result
