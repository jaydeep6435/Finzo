from app.models.model_factory import get_ml_model
from app.adapters.channel_adapter import channel_adapter
from app.config import settings

model = get_ml_model()
target_customers = settings.DEMO_ALLOWED_CUSTOMERS
print("Allowed Customers:", target_customers)

cohort = []
for cid in target_customers:
    preds = model.predict({"customer_id": cid})
    if not preds: continue
    top_rec = preds[0]
    rec_prod_id = str(top_rec.get("product_id", ""))
    rec_cluster_id = top_rec.get("cluster_id", 0)
    rec_channel = channel_adapter.get_recommended_channel(cid, rec_cluster_id, rec_prod_id)
    
    if rec_cluster_id == 2 and rec_prod_id == "P010" and rec_channel == "email":
        cohort.append(cid)

print("Cohort:", cohort)
