"""Deterministic guardrails for generated customer-facing campaign copy."""

import re
from typing import Iterable, Optional
from app.services.genai.schemas import MarketingResponse


class GuardrailValidationError(ValueError):
    """Raised when generated content violates a non-negotiable campaign rule."""
    pass


class SimpleGuardrailValidator:
    """Validate fixed decisions and block unsafe customer-facing language."""

    _EMOJI_PATTERN = re.compile(r"[\U0001F300-\U0001FAFF]")
    _PRODUCT_EMOJIS = (
        ("credit card", "💳"),
        ("card", "💳"),
        ("loan", "🏠"),
        ("home", "🏡"),
        ("vehicle", "🚗"),
        ("two-wheeler", "🛵"),
        ("insurance", "🛡️"),
        ("deposit", "💰"),
        ("fixed deposit", "💰"),
        ("mutual fund", "📈"),
        ("investment", "📈"),
        ("savings", "💳"),
    )
    _INTERNAL_TERMS = (
        "propensity",
        "threshold",
        "model name",
        "cluster",
        "segmentation",
        "ranking",
        "conversion rate",
        "customer score",
        "ml decision",
        "machine learning",
    )
    _UNSUPPORTED_ASSURANCES = (
        "guaranteed",
        "guarantee",
        "pre-approved",
        "preapproved",
        "approval guaranteed",
    )

    def validate(
        self,
        strategy: MarketingResponse,
        *,
        product_name: str,
        recommended_channel: Optional[str],
    ) -> None:
        """Raise a clear error when a campaign violates a deterministic rule."""
        issues: list[str] = []

        if strategy.recommended_product.product_name.strip().casefold() != product_name.strip().casefold():
            # Check if one is a substring of the other (e.g. "Everyday Credit Card" vs "Everyday Credit Card")
            prod_a = strategy.recommended_product.product_name.strip().casefold()
            prod_b = product_name.strip().casefold()
            if prod_a not in prod_b and prod_b not in prod_a:
                issues.append("The response changed the ML-recommended product.")

        if recommended_channel:
            norm_rec = recommended_channel.strip().lower()
            if strategy.channel_strategy.recommended_channel.strip().lower() != norm_rec:
                issues.append("channel_strategy does not preserve the ML-selected channel.")
            if strategy.customer_message.channel.strip().lower() != norm_rec:
                issues.append("customer_message does not preserve the ML-selected channel.")

        customer_copy = self._customer_facing_text(strategy)
        issues.extend(self._find_blocked_terms(customer_copy, self._INTERNAL_TERMS, "internal term"))
        issues.extend(
            self._find_blocked_terms(customer_copy, self._UNSUPPORTED_ASSURANCES, "unsupported assurance")
        )

        if issues:
            raise GuardrailValidationError("Guardrail validation failed: " + " ".join(issues))

    def ensure_customer_emoji(
        self, strategy: MarketingResponse, *, product_name: str
    ) -> MarketingResponse:
        """Add one relevant visual cue when the model returned none."""
        message = strategy.customer_message
        customer_copy = self._customer_facing_text(strategy)
        if self._EMOJI_PATTERN.search(customer_copy):
            return strategy

        emoji = self._emoji_for_product(product_name)
        return strategy.model_copy(
            update={
                "customer_message": message.model_copy(
                    update={"message": f"{emoji} {message.message}"}
                )
            }
        )

    @classmethod
    def _emoji_for_product(cls, product_name: str) -> str:
        normalized_name = product_name.casefold()
        for keyword, emoji in cls._PRODUCT_EMOJIS:
            if keyword in normalized_name:
                return emoji
        return "✨"

    @staticmethod
    def _customer_facing_text(strategy: MarketingResponse) -> str:
        message = strategy.customer_message
        parts = [message.subject, message.message, message.cta]
        if message.headline:
            parts.append(message.headline)
        if message.opening:
            parts.append(message.opening)
        if message.key_benefits:
            parts.extend(message.key_benefits)
        if message.value_statement:
            parts.append(message.value_statement)
        return "\n".join(parts)

    @staticmethod
    def _find_blocked_terms(text: str, terms: Iterable[str], label: str) -> list[str]:
        issues: list[str] = []
        for term in terms:
            if re.search(rf"(?<!\w){re.escape(term)}(?!\w)", text, flags=re.IGNORECASE):
                issues.append(f"Customer-facing copy contains {label} '{term}'.")
        return issues
