import logging
import urllib.request
import json
from app.config import settings

logger = logging.getLogger(__name__)


class DograhVoiceService:
    """
    AI Voice provider: Dograh.

    Architecture:
        Finzo -> DograhVoiceService.initiate_call()
             -> POST https://api.dograh.com/api/v1/public/agent/{agent_uuid}
             -> Dograh connected telephony
             -> Customer Phone

    The caller number is managed entirely inside Dograh (via their connected
    telephony configuration). No from_number is required in the API request.
    """

    def __init__(self):
        self.api_key = settings.DOGRAH_API_KEY
        self.agent_uuid = settings.DOGRAH_AGENT_UUID
        self._base_url = "https://api.dograh.com/api/v1/public/agent"

    @property
    def is_configured(self) -> bool:
        """Returns True only when both required Dograh credentials are present."""
        return bool(self.api_key and self.agent_uuid)

    def _live_endpoint(self) -> str:
        return f"{self._base_url}/{self.agent_uuid}"

    def initiate_call_dry_run(self, customer_phone: str) -> tuple[str, str]:
        """
        DRY_RUN path -- used when DEMO_MODE=false or full-dataset pipeline.
        Does NOT call any external provider.
        Returns a clearly-labelled mock ID that is never confused with a real call.
        """
        mock_id = f"DRY-RUN-DOGRAH-{customer_phone[-4:]}"
        logger.info(f"[DRY RUN] Dograh call skipped. mock_id={mock_id}")
        return mock_id, "dry_run"

    def initiate_call(self, customer_phone: str, context_payload: dict) -> tuple[str, str]:
        """
        Initiate a REAL outbound AI Voice call via Dograh.

        Raises:
            ValueError  -- if DOGRAH_API_KEY or DOGRAH_AGENT_UUID are not set.
                           Callers MUST treat missing credentials as FAIL.
                           This method never silently returns a fake success.

        Returns:
            (call_id: str, status: str)  where status = "initiated" on success.
        """
        if not self.is_configured:
            missing = []
            if not self.api_key:
                missing.append("DOGRAH_API_KEY")
            if not self.agent_uuid:
                missing.append("DOGRAH_AGENT_UUID")
            raise ValueError(
                f"Dograh credentials are not configured. "
                f"Missing: {', '.join(missing)}. "
                f"Set these in backend/.env before attempting a live call."
            )

        voice_strategy = context_payload.get("voice_strategy") or {}

        # Build initial_context containing both the full voice_strategy object and top-level variables
        initial_context = {
            "customer_name": context_payload.get("customer_name", "Customer"),
            "product_name": context_payload.get("product_name", ""),
            "campaign_context": context_payload.get("campaign_context", ""),
            "cta": context_payload.get("cta", voice_strategy.get("call_to_action", "Apply Now")),
            "voice_strategy": {
                "opening": voice_strategy.get("opening", ""),
                "purpose": voice_strategy.get("purpose", ""),
                "product_introduction": voice_strategy.get("product_introduction", ""),
                "customer_relevance": voice_strategy.get("customer_relevance", ""),
                "key_benefits": voice_strategy.get("key_benefits", []),
                "talking_points": voice_strategy.get("talking_points", []),
                "objection_handling": voice_strategy.get("objection_handling", []),
                "closing": voice_strategy.get("closing", ""),
                "call_to_action": voice_strategy.get("call_to_action", ""),
                "recommended_call_period": voice_strategy.get("recommended_call_period", ""),
                "recommended_call_time": voice_strategy.get("recommended_call_time", "")
            },
            "voice_opening": voice_strategy.get("opening", ""),
            "call_purpose": voice_strategy.get("purpose", ""),
            "product_introduction": voice_strategy.get("product_introduction", ""),
            "customer_relevance": voice_strategy.get("customer_relevance", ""),
            "key_benefits": voice_strategy.get("key_benefits", []),
            "talking_points": voice_strategy.get("talking_points", []),
            "objection_handling": voice_strategy.get("objection_handling", []),
            "closing": voice_strategy.get("closing", ""),
            "call_to_action": voice_strategy.get("call_to_action", "")
        }

        payload = {
            "phone_number": customer_phone,
            "initial_context": initial_context
        }

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(self._live_endpoint(), data=data)
        req.add_header("X-API-Key", self.api_key)
        req.add_header("Authorization", f"Bearer {self.api_key}")
        req.add_header("Content-Type", "application/json")

        try:
            with urllib.request.urlopen(req) as response:
                raw = response.read().decode("utf-8")
                try:
                    resp_data = json.loads(raw)
                except Exception:
                    resp_data = {"raw": raw}

                # Dograh returns call/run/session identifier
                call_id = None
                if isinstance(resp_data, dict):
                    call_id = (
                        resp_data.get("call_id")
                        or resp_data.get("call_sid")
                        or resp_data.get("session_id")
                        or resp_data.get("workflow_run_id")
                        or resp_data.get("run_id")
                        or resp_data.get("id")
                        or resp_data.get("data", {}).get("id")
                    )
                if not call_id:
                    call_id = raw if raw else "DOGRAH-INITIATED"

                logger.info(f"[DOGRAH LIVE] Call created successfully. resp={resp_data} call_id={call_id}")
                return str(call_id), "initiated"
        except Exception as e:
            logger.error(f"Dograh AI Call Error: {e}")
            raise


dograh_voice_service = DograhVoiceService()
