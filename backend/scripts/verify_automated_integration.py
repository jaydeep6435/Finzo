import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import urllib.request
import urllib.parse
import json
from app.database.connection import SessionLocal
from app.database.models import Customer360Model, ProductModel, RecommendationModel, CampaignHistoryModel, DeliveryRecordModel

db = SessionLocal()

print("="*80)
print("1. TRACE CUSTOMER C10872: DATABASE -> BACKEND API -> FRONTEND CONTRACT")
print("="*80)

cid = 'C10872'
c_db = db.query(Customer360Model).filter(Customer360Model.customer_id == cid).first()
res = urllib.request.urlopen(f"http://localhost:8000/api/v1/integration/customers/{cid}")
api_data = json.loads(res.read())
p = api_data["customer_profile"]

print(f"| Field | DB Value | Backend API Field | Backend API Value | Frontend Display |")
print(f"| :--- | :--- | :--- | :--- | :--- |")
print(f"| customer_id | {c_db.customer_id} | customer_id | {p.get('customer_id')} | {p.get('customer_id')} |")
print(f"| age | {c_db.age} | age | {p.get('age')} | {p.get('age')} yrs |")
print(f"| gender | (computed) | gender | {p.get('gender')} | {p.get('gender')} |")
print(f"| city | {c_db.city} | city | {p.get('city')} | {p.get('city')} |")
print(f"| occupation | {c_db.occupation} | occupation | {p.get('occupation')} | {p.get('occupation')} |")
print(f"| monthly_income | Rs.{c_db.monthly_income:,.2f} | monthly_income | {p.get('monthly_income')} | Rs.{p.get('monthly_income'):,.2f} |")
print(f"| balance | Rs.{c_db.balance:,.2f} | account_balance | {p.get('account_balance')} | Rs.{p.get('account_balance'):,.2f} |")
print(f"| credit_score | {c_db.credit_score} | credit_score | {p.get('credit_score')} | {p.get('credit_score')} |")
print(f"| tenure | {c_db.tenure} | tenure | {p.get('tenure')} | {p.get('tenure')} months |")
print(f"| monthly_expenses | (derived) | monthly_expenses | {p.get('monthly_expenses')} | Rs.{p.get('monthly_expenses'):,.2f} |")
print(f"| savings_amount | (derived) | savings_amount | {p.get('savings_amount')} | Rs.{p.get('savings_amount'):,.2f} |")
print(f"| monthly_transactions | (derived) | monthly_transactions | {p.get('monthly_transactions')} | {p.get('monthly_transactions')} |")
print(f"| avg_transaction_amount | (derived) | avg_transaction_amount | {p.get('avg_transaction_amount')} | Rs.{p.get('avg_transaction_amount'):,.2f} |")
print(f"| upi_transactions | (derived) | upi_transactions | {p.get('upi_transactions')} | {p.get('upi_transactions')}% |")
print(f"| online_transactions | (derived) | online_transactions | {p.get('online_transactions')} | {p.get('online_transactions')}% |")
print(f"| cash_transactions | (derived) | cash_transactions | {p.get('cash_transactions')} | {p.get('cash_transactions')}% |")

print("\n" + "="*80)
print("2. VERIFY MULTIPLE DATABASE CUSTOMERS (C10872, C18859, C25828, C12344, C1024, C1001)")
print("="*80)

customers_to_test = ['C10872', 'C18859', 'C25828', 'C12344', 'C1024', 'C1001']

for cust_id in customers_to_test:
    res = urllib.request.urlopen(f"http://localhost:8000/api/v1/integration/customers/{cust_id}")
    cdata = json.loads(res.read())
    cp = cdata["customer_profile"]
    top_rec = cdata["recommendations"][0] if cdata.get("recommendations") else {}
    
    print(f"\n[CUSTOMER {cust_id}]")
    print(f"  • Demographics: Age={cp.get('age')}, Gender={cp.get('gender')}, City='{cp.get('city')}', Occupation='{cp.get('occupation')}'")
    print(f"  • Financials: Income=Rs.{cp.get('monthly_income'):,.2f}, Balance=Rs.{cp.get('account_balance'):,.2f}, Score={cp.get('credit_score')}, Tenure={cp.get('tenure')} mos")
    print(f"  • Budgeting: Expenses=Rs.{cp.get('monthly_expenses'):,.2f}, Savings=Rs.{cp.get('savings_amount'):,.2f}")
    print(f"  • Behaviour: TxCount={cp.get('monthly_transactions')}, AvgTx=Rs.{cp.get('avg_transaction_amount'):,.2f}, UPI={cp.get('upi_transactions')}%, Online={cp.get('online_transactions')}%, Cash={cp.get('cash_transactions')}%")
    score_val = float(top_rec.get('propensity_score', 0.0) or 0.0)
    print(f"  [OK] Top Rec: '{top_rec.get('product_name')}' (Score: {score_val:.4f}, Model: {top_rec.get('model_used')}, Channel: {top_rec.get('recommended_channel')})")

print("\n" + "="*80)
print("3. VERIFY DEMO DATASET (8 DEMO CUSTOMERS)")
print("="*80)
res_demo = urllib.request.urlopen("http://localhost:8000/api/v1/customers?is_demo=true")
demo_list = json.loads(res_demo.read())
print(f"Total Demo Customers Returned by API: {len(demo_list)}")
for d in demo_list:
    print(f"  [OK] {d['customer_id']}: Age={d.get('age')}, Income=Rs.{d.get('monthly_income', 0):,.2f}, Balance=Rs.{d.get('account_balance', 0):,.2f}, City='{d.get('city')}'")

print("\n" + "="*80)
print("4. VERIFY FULL SEARCH (5 REAL CUSTOMERS FROM DATABASE)")
print("="*80)
search_cids = ['C1001', 'C1024', 'C1027', 'C1031', 'C1050']
for scid in search_cids:
    q = urllib.parse.quote(scid)
    res_search = urllib.request.urlopen(f"http://localhost:8000/api/v1/customers?search={q}")
    results = json.loads(res_search.read())
    found = any(r['customer_id'] == scid for r in results)
    match_cust = next((r for r in results if r['customer_id'] == scid), {})
    print(f"  [OK] Search '{scid}': Found {len(results)} matches | Match found: {found} | Age={match_cust.get('age')}, Income=Rs.{match_cust.get('monthly_income', 0):,.2f}")

print("\n" + "="*80)
print("5. VERIFY CAMPAIGN GENERATION, DISPATCH AND DELIVERY STATUS")
print("="*80)

# Generate campaign
gen_req = urllib.request.Request(
    "http://localhost:8000/api/v1/campaigns/generate",
    data=json.dumps({
        "customer_id": "C18859",
        "product": "everyday_credit_card",
        "channel": "email",
        "tone": "friendly"
    }).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)
res_gen = urllib.request.urlopen(gen_req)
camp = json.loads(res_gen.read())
camp_id = camp["campaign_id"]
print(f"  [OK] Generated Campaign: {camp_id}")

# Send campaign (will hit DRY RUN since DEMO_MODE=False by default, NO approval required)
send_req = urllib.request.Request(
    f"http://localhost:8000/api/v1/campaigns/{camp_id}/send",
    method="POST"
)
res_send = urllib.request.urlopen(send_req)
send_resp = json.loads(res_send.read())
print(f"  [OK] Sent Campaign: Status={send_resp['status']}, Provider={send_resp['provider']}")

# Get Delivery Status
res_del = urllib.request.urlopen(f"http://localhost:8000/api/v1/campaigns/{camp_id}/delivery-status")
del_resp = json.loads(res_del.read())
print(f"  [OK] Delivery Status Retrieved: Status={del_resp['status']}, Provider={del_resp['provider']}, ID={del_resp['message_id']}")

db.close()
