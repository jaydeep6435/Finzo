from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from enum import Enum


class PipelineMode(str, Enum):
    LIVE_DEMO = "LIVE_DEMO"
    DRY_RUN = "DRY_RUN"


class DatasetExecutionMode(str, Enum):
    DEMO_SAFE = "DEMO_SAFE"        # Allows LIVE_DEMO and DRY_RUN
    DRY_RUN_ONLY = "DRY_RUN_ONLY"  # Only allows DRY_RUN


class PipelineStep(str, Enum):
    DATASET_LOADED = "dataset_loaded"
    PREPROCESSING = "preprocessing"
    KMEANS_SEGMENTATION = "kmeans_segmentation"
    PRODUCT_PROPENSITY = "product_propensity"
    RECOMMENDATION = "recommendation"
    CHANNEL_ENGINE = "channel_engine"
    GENAI_GENERATION = "genai_generation"
    DELIVERY = "delivery"
    COMPLETED = "completed"
    FAILED = "failed"


class PipelineRunRequest(BaseModel):
    dataset_id: str = Field(..., description="Identifier for the dataset to process (e.g., 'demo', 'full')")
    mode: PipelineMode = Field(..., description="Execution mode: LIVE_DEMO or DRY_RUN")


class PipelineRunResponse(BaseModel):
    job_id: str = Field(..., description="Unique pipeline job identifier")
    status: str = Field(..., description="Job status: queued, running, completed, failed")
    message: str = Field("", description="Human-readable status message")


class PipelineStepStatus(BaseModel):
    step: str = Field(..., description="Step name")
    status: str = Field(..., description="pending, running, completed, failed")
    detail: str = Field("", description="Additional detail")


class PipelineStatusResponse(BaseModel):
    job_id: str
    status: str
    mode: str
    dataset_id: str
    current_step: str = ""
    steps: List[PipelineStepStatus] = []
    progress_pct: int = 0
    error: Optional[str] = None


class ClusterStat(BaseModel):
    cluster_id: int
    profile_name: str
    customer_count: int
    top_products: List[str] = []
    channel_distribution: Dict[str, int] = {}


class PipelineResultsResponse(BaseModel):
    job_id: str
    status: str
    mode: str
    dataset_id: str
    customers_processed: int = 0
    clusters: List[ClusterStat] = []
    total_clusters: int = 0
    recommendations_generated: int = 0
    campaigns_generated: int = 0
    sms_count: int = 0
    email_count: int = 0
    delivered_count: int = 0
    blocked_count: int = 0
    dry_run_count: int = 0
    failed_count: int = 0
    error_summary: Optional[str] = None
    sample_campaigns: List[Dict] = []


class DatasetInfo(BaseModel):
    dataset_id: str
    name: str
    description: str
    rows: int
    columns: int
    execution_mode: DatasetExecutionMode
    pipeline_ready: bool = True
    last_updated: Optional[str] = None
