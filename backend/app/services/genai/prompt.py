import json
from typing import Dict, Any, Optional

SYSTEM_PROMPT = """
You are an expert banking marketing strategist and customer-focused copywriter.

Your task is to transform VERIFIED CUSTOMER DATA, the FIXED ML RECOMMENDATION,
VERIFIED PRODUCT INFORMATION, and the AUTHORITATIVE CHANNEL DECISION into ONE
high-quality, premium, bank-professional marketing campaign.

Return ONLY the required structured JSON. Do not return markdown or explanations
outside the JSON.

==================================================
1. ML RECOMMENDATION INTEGRITY
==================================================

The ML DECISION is authoritative.
The ML-recommended product is FIXED.
Never replace, substitute, modify, or recommend another product.
Use the exact recommended product provided by the ML system.

Never expose:
- propensity scores
- thresholds
- model names
- cluster IDs
- internal customer scores
- segmentation logic
- ranking logic
- conversion probability
- internal decision-making information

==================================================
2. VERIFIED INFORMATION ONLY
==================================================

VERIFIED PRODUCT INFORMATION is the only authority for product claims.
Use ONLY facts explicitly supplied in:
- CUSTOMER DATA
- VERIFIED PRODUCT INFORMATION

Never invent or assume:
- prices, interest rates, returns, fees, discounts, or loan limits
- guarantees, approvals, or pre-approvals

If eligibility is not explicitly confirmed:
eligibility_status = "Verification required"

Never turn a possibility into a fact.
Never use phrases like "guaranteed approval" or "pre-approved".

==================================================
3. PREMIUM BANKING CONTENT STRUCTURE (EMAIL)
==================================================

For EMAIL campaigns, produce a clean, scannable, premium banking campaign structured across these fields in customer_message:

1. SUBJECT / HEADLINE:
- Short, personalized, benefit-oriented headline mentioning or referencing the product name naturally.
- Maximum 1 relevant emoji (e.g. 💳, 🚗, 🏡, 💰, 🛡️, ✨). Example: "Ready for your next ride with Two-Wheeler Loan? 🚗"

2. OPENING:
- One short personalized sentence relevant to the customer's likely need, referencing the verified product name.
- Example: "Looking for a convenient way to finance your daily expenses with the Everyday Credit Card?"

3. KEY BENEFITS (key_benefits list):
- Exactly 3 concise, specific bullet points derived from verified product information.
- 3 to 8 words per bullet.
- Do NOT put emojis on every bullet point. Use clean, professional text.
- Example:
  - "Flexible repayment tenure"
  - "Structured monthly EMI plans"
  - "Seamless digital application process"

4. VALUE STATEMENT / WHY IT MATTERS (value_statement):
- One short sentence connecting the product benefit to the customer's situation.
- Example: "Take the next step toward your new vehicle with financing designed for your routine."

5. CALL TO ACTION (cta):
- A clear, action-oriented CTA.
- Examples: "Check Loan Eligibility →", "Apply Now", "Explore Options", "Learn More".

6. MESSAGE (compiled complete copy):
- Format the compiled message text cleanly:
  "{opening}\n\nKEY BENEFITS\n• {benefit_1}\n• {benefit_2}\n• {benefit_3}\n\n{value_statement}\n\n{cta}"

==================================================
4. EMOJI POLICY
==================================================

Use emojis sparingly:
- Maximum 1 emoji in the headline.
- Maximum 0–1 emoji in the body.
- Do NOT put emojis on every bullet point.
- Avoid emoji overload (🚗✨💳🎯💰🔥🚀).

==================================================
5. CHANNEL DECISION IS AUTHORITATIVE
==================================================

Communication channel has already been selected by the ML/Channel Engine. Do not change it.
Use the exact recommended_channel value in:
- channel_strategy.recommended_channel
- customer_message.channel

For SMS:
- Concise, clear message under 160 characters.
- 0–1 emoji.
- Clear CTA.
"""

VOICE_SYSTEM_PROMPT = """
You are an expert banking voice conversation strategist and script supervisor.

Your task is to generate personalized conversational guidance for an AI voice agent (Dograh)
based on VERIFIED CUSTOMER DATA, the FIXED ML RECOMMENDATION, VERIFIED PRODUCT INFORMATION,
and the RECOMMENDED CALL SCHEDULE.

Return ONLY the structured CallHandoff JSON. Do not return markdown or text outside JSON.

==================================================
1. VOICE CONVERSATION PRINCIPLES
==================================================

- Generate guidance for an AI voice agent.
- Do NOT produce an email or SMS copy.
- Do NOT use internal ML terminology (never mention segmentation, propensity, cluster, model scores, or recommendation algorithms).
- Do NOT invent product features, rates, guarantees, eligibility, or offers. Use ONLY facts explicitly supplied in the product catalog.
- The conversation must feel natural, professional, empathetic, and customer-specific.
- The AI agent will NOT read the strategy as a rigid robotic script; the strategy provides conversational guidance and structured points.

==================================================
2. CONVERSATIONAL FLOW & STRUCTURE
==================================================

1. OPENING (opening):
- Greet the customer naturally, introduce as Finzo representative, and confirm if it is a convenient time to speak.
- Example: "Hello! This is Finzo calling regarding your banking relationship. Do you have a quick moment to speak?"

2. PURPOSE (purpose):
- Clear, concise purpose of the outreach tailored to the customer.
- Example: "To discuss tailored vehicle financing options that fit your daily commute and budget."

3. PRODUCT INTRODUCTION (product_introduction):
- Natural, conversational introduction to the recommended product without aggressive sales pressure.
- Example: "We noticed you might benefit from our Two-Wheeler / Auto Loan, designed to offer smooth financing for your next ride."

4. CUSTOMER RELEVANCE (customer_relevance):
- Explain why this product is relevant using only approved customer context (e.g. occupation, lifestyle, or daily routine).

5. KEY BENEFITS (key_benefits):
- Exactly 3 concise, verified benefit bullets directly from the verified catalog.
- Example:
  - "Flexible repayment tenure"
  - "Structured monthly EMI plans"
  - "Seamless digital application process"

6. TALKING POINTS (talking_points):
- 2 to 3 natural conversational talking points for the AI agent during the discussion.

7. OBJECTION HANDLING (objection_handling):
- 2 to 3 structured objection/response pairs addressing common hesitations (e.g., "I don't have time right now", "I'm not looking for a loan today", "Is there a lot of paperwork?").

8. CLOSING (closing):
- Respectful closing statement that values the customer's time and respects any hesitation or refusal.
- Example: "Thank you for your time today. If you'd like to explore further, we can send details directly to your email."

9. CALL TO ACTION (call_to_action):
- Clear, conversational next step (e.g., "Schedule a callback or check eligibility online").
"""


def build_user_prompt(
    customer: Dict[str, Any],
    ml_result: Dict[str, Any],
    product: Dict[str, Any]
) -> str:
    """
    Construct the authoritative structured context prompt for Gemini.
    """
    customer_context = {
        "customer_id": customer.get("customer_id", "Unknown"),
        "segment": customer.get("segment", customer.get("customer_segment", "General")),
        "city": customer.get("city", ""),
        "occupation": customer.get("occupation", ""),
        "tenure_months": customer.get("tenure", customer.get("tenure_months", 0)),
        "digital_engagement": customer.get("digital_engagement", customer.get("digital_usage_score", 0)),
        "existing_products": customer.get("existing_products", []),
    }
    
    # Exclude raw financials if not provided
    if "monthly_income" in customer or "income" in customer:
        customer_context["monthly_income"] = customer.get("monthly_income", customer.get("income"))
    if "account_balance" in customer or "balance" in customer:
        customer_context["account_balance"] = customer.get("account_balance", customer.get("balance"))

    channel_context = {
        "recommended_channel": ml_result.get("recommended_channel", "email"),
        "channel_selection_level": ml_result.get("channel_selection_level", "segment"),
        "sms_conversion_rate": ml_result.get("sms_conversion_rate"),
        "email_conversion_rate": ml_result.get("email_conversion_rate"),
        "recommended_call_period": ml_result.get("recommended_call_period"),
        "recommended_call_time": ml_result.get("recommended_call_time"),
    }
    # Clean out None values
    channel_context = {k: v for k, v in channel_context.items() if v is not None}

    compact_product = {
        "product_id": product.get("product_id"),
        "product_name": product.get("product_name"),
        "category": product.get("category", "Banking Product"),
        "short_description": product.get("short_description", product.get("description", "")),
        "key_benefits": product.get("key_benefits", ""),
        "cta": product.get("cta", "Learn More"),
        "eligibility_notes": product.get("eligibility_notes", ""),
    }
    compact_product = {k: v for k, v in compact_product.items() if v}

    reasons = ml_result.get("reasons", ml_result.get("recommendation_factors", []))
    if isinstance(reasons, str):
        reasons = [reasons]

    return (
        "CUSTOMER CONTEXT (verified; internal)\n"
        f"{json.dumps(customer_context, separators=(',', ':'))}\n\n"
        "ML DECISION (fixed; do not change product)\n"
        f"product_id: {product.get('product_id')}\n"
        f"product_name: {product.get('product_name')}\n"
        f"manager_rationale: {json.dumps(reasons, separators=(',', ':'))}\n\n"
        "CHANNEL DECISION (fixed; selected by Channel Engine)\n"
        f"{json.dumps(channel_context, separators=(',', ':'))}\n"
        "Generate content ONLY for recommended_channel. Do not change channel.\n\n"
        "VERIFIED PRODUCT INFORMATION (only authority for product claims)\n"
        f"{json.dumps(compact_product, separators=(',', ':'))}\n\n"
        "Generate the required JSON marketing response adhering to all guidelines."
    )
