import os
import csv
import json
import shutil

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
data_dir = os.path.join(base_dir, "Data")
demo_data_dir = os.path.join(base_dir, "Demo-Data")
ml_json = os.path.join(base_dir, "ML-Model", "ML", "data", "output", "customer_recommendations.json")

os.makedirs(demo_data_dir, exist_ok=True)

# 8 Selected Customer IDs
SELECTED_IDS = ["C18859", "C25828", "C12344", "C18659", "C1109", "C13639", "C12211", "C10872"]
SELECTED_SET = set(SELECTED_IDS)

print(f"Generating Demo-Data in: {demo_data_dir}")

# 1. Generate Demo-Data/customer360.csv
src_cust = os.path.join(data_dir, "customer360.csv")
dst_cust = os.path.join(demo_data_dir, "customer360.csv")

with open(src_cust, "r", encoding="utf-8") as infile, open(dst_cust, "w", encoding="utf-8", newline="") as outfile:
    reader = csv.DictReader(infile)
    writer = csv.DictWriter(outfile, fieldnames=reader.fieldnames)
    writer.writeheader()
    count = 0
    for row in reader:
        if row["customer_id"] in SELECTED_SET:
            writer.writerow(row)
            count += 1
print(f"1. Created Demo-Data/customer360.csv with {count} customer rows.")

# 2. Copy Demo-Data/product_catalog.csv (All 10 products preserved)
src_prod = os.path.join(data_dir, "product_catalog.csv")
dst_prod = os.path.join(demo_data_dir, "product_catalog.csv")
shutil.copyfile(src_prod, dst_prod)
print("2. Created Demo-Data/product_catalog.csv with all 10 products.")

# 3. Generate Demo-Data/campaign_history_.csv (Subset for selected 8 customers)
src_camp = os.path.join(data_dir, "campaign_history_.csv")
dst_camp = os.path.join(demo_data_dir, "campaign_history_.csv")

with open(src_camp, "r", encoding="utf-8") as infile, open(dst_camp, "w", encoding="utf-8", newline="") as outfile:
    reader = csv.DictReader(infile)
    writer = csv.DictWriter(outfile, fieldnames=reader.fieldnames)
    writer.writeheader()
    camp_count = 0
    for row in reader:
        if row["customer_id"] in SELECTED_SET:
            writer.writerow(row)
            camp_count += 1
print(f"3. Created Demo-Data/campaign_history_.csv with {camp_count} campaign history rows.")

# 4. Generate Demo-Data/demo_contacts.example.csv
example_contacts_path = os.path.join(demo_data_dir, "demo_contacts.example.csv")
with open(example_contacts_path, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["customer_id", "email", "phone", "is_demo"])
    for cid in SELECTED_IDS:
        writer.writerow([cid, f"demo_{cid.lower()}@example.com", f"+91987654{cid[1:]}", "true"])
print("4. Created Demo-Data/demo_contacts.example.csv template.")

# 5. Generate default local Demo-Data/demo_contacts.csv (if not exists)
contacts_path = os.path.join(demo_data_dir, "demo_contacts.csv")
if not os.path.exists(contacts_path):
    shutil.copyfile(example_contacts_path, contacts_path)
    print("5. Created default local Demo-Data/demo_contacts.csv.")
else:
    print("5. Demo-Data/demo_contacts.csv already exists.")

print("\nDemo Data generation complete!")
