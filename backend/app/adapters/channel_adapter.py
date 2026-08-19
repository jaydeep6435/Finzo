import os
import sys
import logging
from pathlib import Path
from app.config import settings

logger = logging.getLogger("channel_adapter")

# Add ML-Model/ML directory to sys.path to import ML modules
base_path = os.path.dirname(os.path.abspath(__file__))
ml_model_dir = os.path.abspath(os.path.join(base_path, "..", "..", "..", "ML-Model"))
if ml_model_dir not in sys.path:
    sys.path.append(ml_model_dir)

from ML.channel.channel_engine import ChannelEngine

class ChannelAdapter:
    """
    Adapter between the backend and the ML Channel Engine.
    Instantiates the ChannelEngine using dynamic path resolution.
    """
    def __init__(self):
        # Resolve ML-Model directory path
        self.base_dir = Path(ml_model_dir)
        try:
            self.engine = ChannelEngine(base_dir=self.base_dir)
            logger.info("Successfully initialized ChannelEngine.")
        except Exception as e:
            logger.error(f"Failed to initialize ChannelEngine: {e}")
            raise e

    def get_recommended_channel(self, customer_id: str, customer_segment: int, product_id: str) -> str:
        """
        Invokes the ChannelEngine to deterministic select SMS or Email.
        Maps the output to the backend canonical channel format (lowercase: 'sms' or 'email').
        """
        # Ensure product_id is mapped to the format expected by ChannelEngine (e.g. 'P001'–'P010')
        # If it is already P001-P010, use it directly. Otherwise map it.
        raw_product_id = product_id
        reverse_mapping = {
            "everyday_credit_card": "P001",
            "premium_rewards_credit_card": "P002",
            "quick_personal_loan": "P003",
            "dream_home_loan": "P004",
            "secure_fixed_deposit": "P005",
            "growth_mutual_fund_plan": "P006",
            "family_life_insurance": "P007",
            "premium_savings_account": "P008",
            "digital_first_savings_account": "P009",
            "two_wheeler_auto_loan": "P010"
        }
        if product_id in reverse_mapping:
            raw_product_id = reverse_mapping[product_id]

        try:
            result = self.engine.select_channel(
                customer_id=customer_id,
                customer_segment=int(customer_segment),
                recommended_product=raw_product_id
            )
            selected_channel = result.get("recommended_channel", "Email")
            # Map 'SMS' -> 'sms', 'Email' -> 'email'
            return selected_channel.lower()
        except Exception as e:
            logger.warning(f"Error in ChannelEngine.select_channel for {customer_id}: {e}. Falling back to 'email'.")
            return "email"

channel_adapter = ChannelAdapter()
