import csv
import json
import os

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
cust_csv = os.path.join(base_dir, "Data", "customer360.csv")
ml_json = os.path.join(base_dir, "ML-Model", "ML", "data", "output", "customer_recommendations.json")

with open(cust_csv, "r", encoding="utf-8") as f:
    cust_rows = {r["customer_id"]: r for r in csv.DictReader(f)}

with open(ml_json, "r", encoding="utf-8") as f:
    content = f.read().lstrip('-').strip()
    ml_recs = json.loads(content)

# Target top products to cover all major financial categories
target_products = ["P001", "P002", "P003", "P004", "P005", "P006", "P007", "P010"]
selected = []
used_cities = set()
used_clusters = set()

for prod in target_products:
    candidates = []
    for cid, entry in ml_recs.items():
        if cid in cust_rows:
            recs = entry.get("recommendations", [])
            if recs and recs[0]["product_id"] == prod:
                top = recs[0]
                candidates.append({
                    "customer_id": cid,
                    "city": cust_rows[cid]["city"],
                    "occupation": cust_rows[cid]["occupation"],
                    "cluster_id": entry.get("segment", 0),
                    "top_product": prod,
                    "top_prod_name": top.get("product_name", ""),
                    "rank": top["rank"],
                    "propensity": float(top["propensity"]),
                    "threshold": float(top["threshold"]),
                    "rec_count": len(recs)
                })
    candidates.sort(key=lambda x: (x["rec_count"], x["propensity"]), reverse=True)
    chosen = None
    for c in candidates:
        if c["city"] not in used_cities or c["cluster_id"] not in used_clusters:
            chosen = c
            break
    if not chosen:
        chosen = candidates[0]
    selected.append(chosen)
    used_cities.add(chosen["city"])
    used_clusters.add(chosen["cluster_id"])

print("SELECTED 8 DEMO CUSTOMERS:")
print(f"| Customer ID | Cluster | Top Product | Rank | Propensity | Threshold | Recs Count | City | Occupation |")
print("|" + "-"*13 + "|" + "-"*9 + "|" + "-"*35 + "|" + "-"*6 + "|" + "-"*12 + "|" + "-"*11 + "|" + "-"*12 + "|" + "-"*12 + "|" + "-"*14 + "|")
for s in selected:
    print(f"| {s['customer_id']:<11} | Cluster {s['cluster_id']:<1} | {s['top_product']} - {s['top_prod_name']:<28} | {s['rank']:<4} | {s['propensity']:<10.4f} | {s['threshold']:<9.4f} | {s['rec_count']:<10} | {s['city']:<10} | {s['occupation']:<12} |")
