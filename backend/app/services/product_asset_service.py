"""Deterministic Cloudinary Product Asset and Landing Page Service for Finzo Banking Products."""

import os
import logging
from typing import Dict, Any, Optional
from app.config import settings

logger = logging.getLogger(__name__)

# Master Product Asset Mapping: Authoritative Product ID -> Metadata & Cloudinary Public IDs
PRODUCT_ASSET_MAP: Dict[str, Dict[str, Any]] = {
    "P001": {
        "product_id": "P001",
        "product_key": "everyday_credit_card",
        "product_name": "Everyday Credit Card",
        "cloudinary_public_id": "P001_gvb0u2",
        "filename": "P001.png",
        "landing_slug": "everyday-credit-card",
        "default_cta": "Apply Now",
    },
    "P002": {
        "product_id": "P002",
        "product_key": "premium_rewards_credit_card",
        "product_name": "Premium Rewards Credit Card",
        "cloudinary_public_id": "P002_bjg2tj",
        "filename": "P002.png",
        "landing_slug": "premium-rewards-credit-card",
        "default_cta": "Explore Card",
    },
    "P003": {
        "product_id": "P003",
        "product_key": "quick_personal_loan",
        "product_name": "Quick Personal Loan",
        "cloudinary_public_id": "P003_qhlhcs",
        "filename": "P003.png",
        "landing_slug": "quick-personal-loan",
        "default_cta": "Check Eligibility",
    },
    "P004": {
        "product_id": "P004",
        "product_key": "dream_home_loan",
        "product_name": "Dream Home Loan",
        "cloudinary_public_id": "P004_dp4e2l",
        "filename": "P004.png",
        "landing_slug": "dream-home-loan",
        "default_cta": "Check Home Loan Eligibility",
    },
    "P005": {
        "product_id": "P005",
        "product_key": "secure_fixed_deposit",
        "product_name": "Secure Fixed Deposit",
        "cloudinary_public_id": "P005_s5aont",
        "filename": "P005.png",
        "landing_slug": "secure-fixed-deposit",
        "default_cta": "Start Fixed Deposit",
    },
    "P006": {
        "product_id": "P006",
        "product_key": "growth_mutual_fund_plan",
        "product_name": "Growth Mutual Fund Plan",
        "cloudinary_public_id": "P006_ltbyoj",
        "filename": "P006.png",
        "landing_slug": "growth-mutual-fund-plan",
        "default_cta": "Learn More",
    },
    "P007": {
        "product_id": "P007",
        "product_key": "family_life_insurance",
        "product_name": "Family Life Insurance",
        "cloudinary_public_id": "P007_zunwmx",
        "filename": "P007.png",
        "landing_slug": "family-life-insurance",
        "default_cta": "Explore Protection",
    },
    "P008": {
        "product_id": "P008",
        "product_key": "premium_savings_account",
        "product_name": "Premium Savings Account",
        "cloudinary_public_id": "P008_qfrcc4",
        "filename": "P008.png",
        "landing_slug": "premium-savings-account",
        "default_cta": "Upgrade Account",
    },
    "P009": {
        "product_id": "P009",
        "product_key": "digital_first_savings_account",
        "product_name": "Digital-First Savings Account",
        "cloudinary_public_id": "P009_qvmqd1",
        "filename": "P009.png",
        "landing_slug": "digital-first-savings-account",
        "default_cta": "Open Account",
    },
    "P010": {
        "product_id": "P010",
        "product_key": "two_wheeler_auto_loan",
        "product_name": "Two-Wheeler / Auto Loan",
        "cloudinary_public_id": "P010_kirvja",
        "filename": "P010.png",
        "landing_slug": "two-wheeler-auto-loan",
        "default_cta": "Apply for Auto Loan",
    },
}

KEY_TO_PRODUCT_ID: Dict[str, str] = {
    meta["product_key"]: pid for pid, meta in PRODUCT_ASSET_MAP.items()
}


class ProductAssetService:
    """Provides authoritative, deterministic Cloudinary image and destination URL resolution for products."""

    def __init__(self):
        self.cloud_name = getattr(settings, "CLOUDINARY_CLOUD_NAME", "ditubksgl")
        self.cloudinary_base_url = getattr(settings, "CLOUDINARY_BASE_URL", "https://res.cloudinary.com").rstrip("/")
        self.landing_base_url = settings.PRODUCT_LANDING_BASE_URL.rstrip("/")
        self.local_dir = settings.PRODUCT_ASSETS_LOCAL_DIR

    def build_cloudinary_url(self, public_id: str) -> str:
        """Construct the authoritative, publicly accessible Cloudinary HTTPS image delivery URL with email-optimized transformation."""
        return f"{self.cloudinary_base_url}/{self.cloud_name}/image/upload/f_auto,q_auto,w_600,c_limit/{public_id}"

    def resolve_product_id(self, product_id_or_key: str) -> Optional[str]:
        """Normalize any product key or ID to standard catalog ID (e.g. P001)."""
        if not product_id_or_key:
            return None
        cleaned = str(product_id_or_key).strip()
        if cleaned in PRODUCT_ASSET_MAP:
            return cleaned

        norm_key = cleaned.lower().replace("-", "_").replace(" ", "_")
        if norm_key in KEY_TO_PRODUCT_ID:
            return KEY_TO_PRODUCT_ID[norm_key]

        # Match by product name
        for pid, meta in PRODUCT_ASSET_MAP.items():
            if meta["product_name"].lower() == cleaned.lower():
                return pid

        return None

    def get_product_asset(self, product_id_or_key: str) -> Optional[Dict[str, Any]]:
        """Return the authoritative asset and destination mapping for a product."""
        pid = self.resolve_product_id(product_id_or_key)
        if not pid or pid not in PRODUCT_ASSET_MAP:
            logger.warning(f"Product asset mapping not found for '{product_id_or_key}'. Graceful omit.")
            return None

        meta = PRODUCT_ASSET_MAP[pid]
        cloudinary_public_id = meta["cloudinary_public_id"]
        image_url = self.build_cloudinary_url(cloudinary_public_id)
        landing_page_url = f"{self.landing_base_url}/{meta['landing_slug']}"

        return {
            "product_id": pid,
            "product_key": meta["product_key"],
            "product_name": meta["product_name"],
            "cloudinary_public_id": cloudinary_public_id,
            "filename": meta["filename"],
            "image_url": image_url,
            "landing_page_url": landing_page_url,
            "cta_text": meta["default_cta"],
            "has_local_file": self.has_local_file(pid),
        }

    def get_asset_info(self, product_id_or_key: str) -> Optional[Dict[str, Any]]:
        """Backward-compatible alias for get_product_asset."""
        return self.get_product_asset(product_id_or_key)

    def get_product_image_path(self, product_id_or_key: str) -> Optional[str]:
        """Resolve validated local filesystem path for product image (e.g. backend/data/product_assets/P001.png)."""
        pid = self.resolve_product_id(product_id_or_key)
        if not pid or pid not in PRODUCT_ASSET_MAP:
            return None
        meta = PRODUCT_ASSET_MAP[pid]
        filename = meta["filename"]

        candidates = [
            os.path.join(self.local_dir, filename),
            os.path.join("data", "product_assets", filename),
            os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data", "product_assets", filename)),
        ]
        for p in candidates:
            if os.path.exists(p) and os.path.isfile(p):
                return os.path.abspath(p)
        return None

    def get_product_cid(self, product_id_or_key: str) -> Optional[str]:
        """Generate deterministic Content-ID for inline email attachment (e.g. finzo-product-P001)."""
        pid = self.resolve_product_id(product_id_or_key)
        if not pid or pid not in PRODUCT_ASSET_MAP:
            return None
        return f"finzo-product-{pid}"

    def has_local_file(self, product_id: str) -> bool:
        """Check if master image asset exists on local disk."""
        path = self.get_product_image_path(product_id)
        return path is not None and os.path.exists(path)

    def get_image_url(self, product_id_or_key: str) -> Optional[str]:
        """Resolve public HTTPS Cloudinary image URL for product."""
        info = self.get_product_asset(product_id_or_key)
        return info["image_url"] if info else None

    def get_product_image_url(self, product_id_or_key: str) -> Optional[str]:
        """Resolve public HTTPS Cloudinary image URL for product (requirement alias)."""
        return self.get_image_url(product_id_or_key)

    def get_landing_page_url(self, product_id_or_key: str) -> str:
        """Resolve landing page URL for product, falling back to root landing page."""
        info = self.get_product_asset(product_id_or_key)
        if info:
            return info["landing_page_url"]
        return self.landing_base_url


product_asset_service = ProductAssetService()
