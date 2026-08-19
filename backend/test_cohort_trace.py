import io
import sys

# Ensure UTF-8 stdout encoding on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app.services.campaign_service import campaign_service
from app.services.product_asset_service import product_asset_service
from app.services.email_service import build_sendgrid_payload, MockEmailProvider
from app.services.notification_service import notification_service

# Replace email_provider with MockEmailProvider to inspect exact parameters without sending
mock_provider = MockEmailProvider()
notification_service.email_provider = mock_provider

# Test dispatch cohort for P003, email, segment_id=5 (Customer C12344 is in cluster 5)
res = campaign_service.generate_and_dispatch_cohort(
    product_id="P003",
    channel="email",
    tone="professional",
    segment_id=5,
    is_demo_only=True,
    dispatch_mode="manual",
)

print("Cohort Response:", res)
for camp in res["generated_campaigns"]:
    print(f"Camp ID: {camp.campaign_id}, Customer: {camp.customer_id}, Product: {camp.product}, Product Name: {camp.product_name}")

# Also test with product_id="quick_personal_loan"
res_key = campaign_service.generate_and_dispatch_cohort(
    product_id="quick_personal_loan",
    channel="email",
    tone="professional",
    segment_id=5,
    is_demo_only=True,
    dispatch_mode="manual",
)
print("Cohort Response with key:", res_key)

# Also test what happens if segment_id is None or segment_id=2 (if user passes segment_id=2 with product_id="P003")
res_seg2 = campaign_service.generate_and_dispatch_cohort(
    product_id="P003",
    channel="email",
    tone="professional",
    segment_id=2,
    is_demo_only=True,
    dispatch_mode="manual",
)
print("Cohort Response with segment_id=2:", res_seg2)
