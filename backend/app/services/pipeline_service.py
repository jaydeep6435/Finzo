import uuid
import logging
import threading
from datetime import datetime
from typing import Dict, Any, Optional, List
from collections import defaultdict

from app.schemas.pipeline import (
    PipelineMode, PipelineStep, PipelineStepStatus,
    PipelineStatusResponse, PipelineResultsResponse, ClusterStat,
)
from app.services.genai_service import resolve_product_from_catalog, INTERNAL_TO_CATALOG_ID
from app.config import settings

logger = logging.getLogger("pipeline_service")

# Cluster ID → Profile Name mapping (mirrors recommendation_service.py)
CLUSTER_PROFILE_NAMES = {
    0: "High Income",
    1: "High Investment Spend",
    2: "High Recency",
    3: "Low Credit Score",
    4: "Low Investment Spend",
    5: "Low Savings Behavior",
    6: "Low Spend Value",
    7: "Low Tenure",
}

ALL_STEPS = [
    PipelineStep.DATASET_LOADED,
    PipelineStep.PREPROCESSING,
    PipelineStep.KMEANS_SEGMENTATION,
    PipelineStep.PRODUCT_PROPENSITY,
    PipelineStep.RECOMMENDATION,
    PipelineStep.CHANNEL_ENGINE,
    PipelineStep.GENAI_GENERATION,
    PipelineStep.DELIVERY,
    PipelineStep.COMPLETED,
]


class PipelineJob:
    """In-memory state for a single pipeline execution job."""

    def __init__(self, job_id: str, dataset_id: str, mode: PipelineMode):
        self.job_id = job_id
        self.dataset_id = dataset_id
        self.mode = mode
        self.status = "queued"
        self.current_step = ""
        self.steps: Dict[str, str] = {s.value: "pending" for s in ALL_STEPS}
        self.error: Optional[str] = None
        self.started_at: Optional[str] = None
        self.completed_at: Optional[str] = None

        # Results counters
        self.customers_processed = 0
        self.recommendations_generated = 0
        self.campaigns_generated = 0
        self.sms_count = 0
        self.email_count = 0
        self.delivered_count = 0
        self.blocked_count = 0
        self.dry_run_count = 0
        self.failed_count = 0
        self.cluster_stats: Dict[int, Dict[str, Any]] = {}
        self.sample_campaigns: List[Dict] = []

    def mark_step(self, step: PipelineStep, status: str, detail: str = ""):
        self.steps[step.value] = status
        self.current_step = step.value
        logger.info(f"[Pipeline {self.job_id}] Step '{step.value}' → {status}. {detail}")

    def get_progress_pct(self) -> int:
        completed = sum(1 for s in self.steps.values() if s == "completed")
        return int((completed / len(self.steps)) * 100)


class PipelineService:
    """
    Orchestrates the full Finzo ML → GenAI → Delivery pipeline.
    Supports LIVE_DEMO and DRY_RUN execution modes.
    Runs as a background thread to avoid blocking the HTTP request.
    """

    def __init__(self):
        self._jobs: Dict[str, PipelineJob] = {}
        self._lock = threading.Lock()

    def get_job(self, job_id: str) -> Optional[PipelineJob]:
        return self._jobs.get(job_id)

    def is_running(self) -> bool:
        """Check if any pipeline job is currently running."""
        return any(j.status == "running" for j in self._jobs.values())

    def start_pipeline(self, dataset_id: str, mode: PipelineMode) -> PipelineJob:
        """Start a new pipeline job in a background thread."""
        with self._lock:
            if self.is_running():
                raise ValueError("A pipeline job is already running. Wait for it to finish.")

        job_id = f"JOB-{uuid.uuid4().hex[:8].upper()}"
        job = PipelineJob(job_id=job_id, dataset_id=dataset_id, mode=mode)
        self._jobs[job_id] = job

        thread = threading.Thread(target=self._execute_pipeline, args=(job,), daemon=True)
        thread.start()

        return job

    def _execute_pipeline(self, job: PipelineJob):
        """Main pipeline execution logic — runs in a background thread."""
        job.status = "running"
        job.started_at = datetime.now().isoformat()

        try:
            # ── Step 1: Load Dataset ──
            job.mark_step(PipelineStep.DATASET_LOADED, "running")
            customer_ids = self._load_dataset(job.dataset_id)
            job.mark_step(PipelineStep.DATASET_LOADED, "completed", f"{len(customer_ids)} customers")

            # ── Step 2: Preprocessing ──
            job.mark_step(PipelineStep.PREPROCESSING, "running")
            # Preprocessing was done offline during ML pipeline. Mark as complete.
            job.mark_step(PipelineStep.PREPROCESSING, "completed", "Using pre-processed features")

            # ── Step 3: K-Means Segmentation ──
            job.mark_step(PipelineStep.KMEANS_SEGMENTATION, "running")
            # Segmentation was done offline. We read cluster assignments from model output.
            job.mark_step(PipelineStep.KMEANS_SEGMENTATION, "completed", "Cluster assignments loaded")

            # ── Step 4: Product Propensity ──
            job.mark_step(PipelineStep.PRODUCT_PROPENSITY, "running")
            job.mark_step(PipelineStep.PRODUCT_PROPENSITY, "completed", "Propensity scores loaded")

            # ── Step 5: Recommendations ──
            job.mark_step(PipelineStep.RECOMMENDATION, "running")
            all_recs = self._load_recommendations(customer_ids)
            job.recommendations_generated = sum(len(r) for r in all_recs.values())
            job.mark_step(PipelineStep.RECOMMENDATION, "completed", f"{job.recommendations_generated} recommendations")

            # ── Step 6: Channel Engine ──
            job.mark_step(PipelineStep.CHANNEL_ENGINE, "running")
            channel_assignments = self._run_channel_engine(all_recs)
            job.mark_step(PipelineStep.CHANNEL_ENGINE, "completed", f"Channels assigned for {len(channel_assignments)} customers")

            # ── Step 7: GenAI Campaign Generation ──
            job.mark_step(PipelineStep.GENAI_GENERATION, "running")
            campaigns = self._generate_campaigns(job, all_recs, channel_assignments)
            job.campaigns_generated = len(campaigns)
            job.mark_step(PipelineStep.GENAI_GENERATION, "completed", f"{len(campaigns)} campaigns generated")

            # ── Step 8: Delivery ──
            job.mark_step(PipelineStep.DELIVERY, "running")
            self._execute_delivery(job, campaigns)
            job.mark_step(PipelineStep.DELIVERY, "completed")

            # ── Step 9: Build cluster stats ──
            self._build_cluster_stats(job, all_recs, channel_assignments)

            job.customers_processed = len(customer_ids)
            job.mark_step(PipelineStep.COMPLETED, "completed")
            job.status = "completed"

        except Exception as e:
            logger.error(f"[Pipeline {job.job_id}] FAILED: {e}", exc_info=True)
            job.error = str(e)
            job.status = "failed"
            job.mark_step(PipelineStep.FAILED, "failed", str(e))

        job.completed_at = datetime.now().isoformat()

    def _load_dataset(self, dataset_id: str) -> List[str]:
        """Load customer IDs for the given dataset."""
        demo_aliases = {"demo", "demo_set", "demo_set_01"}
        full_aliases = {"full", "full_dataset", "full_dataset_01", "full_database_01"}

        if dataset_id in demo_aliases:
            return list(settings.DEMO_ALLOWED_CUSTOMERS)
        elif dataset_id in full_aliases:
            # Load all customers that have pre-computed ML recommendations
            from app.models.model_factory import get_ml_model
            model = get_ml_model()
            if hasattr(model, '_recommendations_data') and model._recommendations_data:
                return list(model._recommendations_data.keys())
            from app.repositories.customer_repository import get_customer_repository
            repo = get_customer_repository()
            all_custs = repo.get_all_customers()
            return [c.customer_id for c in all_custs]
        else:
            raise ValueError(f"Unknown dataset_id: {dataset_id}")

    def _load_recommendations(self, customer_ids: List[str]) -> Dict[str, List[Dict]]:
        """Load pre-computed ML recommendations for each customer."""
        from app.models.model_factory import get_ml_model
        model = get_ml_model()
        
        all_recs = {}
        for cid in customer_ids:
            preds = model.predict({"customer_id": cid})
            if preds:
                all_recs[cid] = preds
        return all_recs

    def _run_channel_engine(self, all_recs: Dict[str, List[Dict]]) -> Dict[str, Dict[str, str]]:
        """Run Channel Engine for each customer's top recommendation."""
        from app.adapters.channel_adapter import channel_adapter

        assignments = {}
        for cid, recs in all_recs.items():
            if not recs:
                continue
            top = recs[0]
            cluster_id = top.get("cluster_id", 0)
            product_id = top.get("product_id", "P001")
            channel = channel_adapter.get_recommended_channel(
                customer_id=cid,
                customer_segment=cluster_id,
                product_id=product_id,
            )
            assignments[cid] = {
                "channel": channel,
                "product_id": product_id,
                "cluster_id": cluster_id,
            }
        return assignments

    def _generate_campaigns(
        self,
        job: PipelineJob,
        all_recs: Dict[str, List[Dict]],
        channel_assignments: Dict[str, Dict[str, str]],
    ) -> List[Dict]:
        """Generate GenAI campaigns for each customer."""
        from app.services.campaign_service import campaign_service

        campaigns = []
        for cid, recs in all_recs.items():
            if not recs:
                continue
            top = recs[0]
            assignment = channel_assignments.get(cid, {})
            channel = assignment.get("channel", "email")
            product_id = top.get("product_id", "P001")
            product_name = top.get("product_name", "")

            # Resolve product name from catalog
            product_catalog = resolve_product_from_catalog(product_id)
            if product_catalog:
                product_name = product_catalog["product_name"]

            rec_details = {
                "propensity_score": top.get("propensity_score", 0),
                "threshold": top.get("threshold", 0),
                "model_used": top.get("model_used", "xgboost"),
                "rank": top.get("rank", 1),
                "reasons": top.get("reasons", []),
            }

            try:
                campaign = campaign_service.generate_campaign(
                    customer_id=cid,
                    product=product_id,
                    channel=channel,
                    tone="professional",
                    recommendation_details=rec_details,
                )
                if campaign:
                    campaigns.append(campaign.model_dump())
                    if channel.lower() == "sms":
                        job.sms_count += 1
                    else:
                        job.email_count += 1

                    # Keep up to 5 sample campaigns for the results summary
                    if len(job.sample_campaigns) < 5:
                        job.sample_campaigns.append({
                            "campaign_id": campaign.campaign_id,
                            "customer_id": cid,
                            "product_name": campaign.product_name or product_name,
                            "channel": channel,
                            "subject": campaign.subject,
                            "message": campaign.message[:200] + "..." if len(campaign.message) > 200 else campaign.message,
                            "status": campaign.status.value if hasattr(campaign.status, 'value') else str(campaign.status),
                        })
            except Exception as e:
                logger.warning(f"[Pipeline {job.job_id}] Campaign generation failed for {cid}: {e}")
                job.failed_count += 1

        return campaigns

    def _execute_delivery(self, job: PipelineJob, campaigns: List[Dict]):
        """Execute delivery based on pipeline mode."""
        from app.services.notification_service import notification_service
        from app.services.campaign_service import campaign_service

        for camp_dict in campaigns:
            campaign_id = camp_dict.get("campaign_id", "")

            if job.mode == PipelineMode.DRY_RUN:
                # DRY_RUN: Never send. Mark as dry_run.
                try:
                    campaign = campaign_service.get_campaign_by_id(campaign_id)
                    if campaign:
                        updated = campaign.model_dump()
                        updated["status"] = "dry_run"
                        from app.schemas.campaign import CampaignResponse
                        campaign_service.repository.update_campaign(
                            campaign_id, CampaignResponse(**updated)
                        )
                except Exception:
                    pass
                job.dry_run_count += 1

            elif job.mode == PipelineMode.LIVE_DEMO:
                customer_id = camp_dict.get("customer_id", "")

                # Safety: Only send to allowlisted demo customers
                if customer_id not in settings.DEMO_ALLOWED_CUSTOMERS:
                    job.blocked_count += 1
                    continue

                try:
                    # Auto-approve then send
                    campaign_service.approve_campaign(campaign_id)
                    notification_service.send_campaign(campaign_id)
                    job.delivered_count += 1
                except Exception as e:
                    logger.warning(f"[Pipeline {job.job_id}] Delivery failed for {campaign_id}: {e}")
                    job.failed_count += 1

    def _build_cluster_stats(
        self,
        job: PipelineJob,
        all_recs: Dict[str, List[Dict]],
        channel_assignments: Dict[str, Dict[str, str]],
    ):
        """Aggregate cluster-level statistics from the pipeline run."""
        cluster_data: Dict[int, Dict[str, Any]] = defaultdict(lambda: {
            "count": 0,
            "products": defaultdict(int),
            "channels": defaultdict(int),
        })

        for cid, recs in all_recs.items():
            if not recs:
                continue
            top = recs[0]
            cluster_id = top.get("cluster_id", 0)
            product_id = top.get("product_id", "")
            channel = channel_assignments.get(cid, {}).get("channel", "email")

            # Resolve product name
            product_catalog = resolve_product_from_catalog(product_id)
            product_name = product_catalog["product_name"] if product_catalog else product_id

            cluster_data[cluster_id]["count"] += 1
            cluster_data[cluster_id]["products"][product_name] += 1
            cluster_data[cluster_id]["channels"][channel] += 1

        for cid_key, data in sorted(cluster_data.items()):
            # Top 3 products by count
            sorted_products = sorted(data["products"].items(), key=lambda x: -x[1])
            top_products = [p[0] for p in sorted_products[:3]]

            job.cluster_stats[cid_key] = {
                "cluster_id": cid_key,
                "profile_name": CLUSTER_PROFILE_NAMES.get(cid_key, f"Cluster {cid_key}"),
                "customer_count": data["count"],
                "top_products": top_products,
                "channel_distribution": dict(data["channels"]),
            }

    def get_status(self, job_id: str) -> Optional[PipelineStatusResponse]:
        job = self._jobs.get(job_id)
        if not job:
            return None
        
        steps = [
            PipelineStepStatus(step=s.value, status=job.steps.get(s.value, "pending"))
            for s in ALL_STEPS if s != PipelineStep.FAILED
        ]

        return PipelineStatusResponse(
            job_id=job.job_id,
            status=job.status,
            mode=job.mode.value,
            dataset_id=job.dataset_id,
            current_step=job.current_step,
            steps=steps,
            progress_pct=job.get_progress_pct(),
            error=job.error,
        )

    def get_results(self, job_id: str) -> Optional[PipelineResultsResponse]:
        job = self._jobs.get(job_id)
        if not job:
            return None

        clusters = [
            ClusterStat(**data) for data in job.cluster_stats.values()
        ]

        return PipelineResultsResponse(
            job_id=job.job_id,
            status=job.status,
            mode=job.mode.value,
            dataset_id=job.dataset_id,
            customers_processed=job.customers_processed,
            clusters=clusters,
            total_clusters=len(clusters),
            recommendations_generated=job.recommendations_generated,
            campaigns_generated=job.campaigns_generated,
            sms_count=job.sms_count,
            email_count=job.email_count,
            delivered_count=job.delivered_count,
            blocked_count=job.blocked_count,
            dry_run_count=job.dry_run_count,
            failed_count=job.failed_count,
            error_summary=job.error,
            sample_campaigns=job.sample_campaigns,
        )


pipeline_service = PipelineService()
