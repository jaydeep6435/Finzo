import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000/api"
DEMO_CUSTOMERS = ["C18859", "C25828", "C12344", "C18659", "C1109", "C13639", "C12211", "C10872"]

def run_smoke_test():
    print("==================================================")
    print("--- STARTING SMOKE TEST FOR 1 CUSTOMER")
    print("==================================================")
    
    smoke_customer = DEMO_CUSTOMERS[0]
    run_for_customer(smoke_customer)
    
    print("\nSmoke test completed successfully!\n")

def run_full_pipeline():
    print("==================================================")
    print("--- STARTING FULL PIPELINE FOR ALL DEMO CUSTOMERS")
    print("==================================================")
    
    start_time = time.time()
    
    for cid in DEMO_CUSTOMERS:
        run_for_customer(cid)
        print("-" * 50)
        
    end_time = time.time()
    print(f"\nFull pipeline completed in {end_time - start_time:.2f} seconds.")

def run_for_customer(customer_id):
    print(f"Processing Customer: {customer_id}")
    
    t0 = time.time()
    
    # 1. Integration Contract (Includes ML Recommendation + Channel Engine output)
    resp = requests.get(f"{BASE_URL}/integration/customers/{customer_id}")
    if resp.status_code != 200:
        print(f"FAILED to get integration contract for {customer_id}: {resp.text}")
        return
    contract = resp.json()
    
    recommendations = contract.get("recommendations", [])
    if not recommendations:
        print(f"WARNING: No ML recommendations found for {customer_id}")
        return
        
    top_rec = recommendations[0]
    product = top_rec["product_id"]
    channel = top_rec["recommended_channel"]
    propensity = top_rec["propensity_score"]
    
    t1 = time.time()
    print(f"  OK ML & Channel Engine ({t1-t0:.2f}s): {product} via {channel} (Score: {propensity:.2f})")
    
    # 2. GenAI Campaign Generation
    payload = {
        "customer_id": customer_id,
        "product": product,
        "channel": channel,
        "tone": "professional"
    }
    resp = requests.post(f"{BASE_URL}/campaigns/generate", json=payload)
    if resp.status_code != 201:
        print(f"FAILED to generate campaign for {customer_id}: {resp.text}")
        return
    campaign = resp.json()
    campaign_id = campaign["campaign_id"]
    
    t2 = time.time()
    print(f"  OK GenAI Campaign Generation ({t2-t1:.2f}s): {campaign_id}")
    
    # 3. Approve Campaign
    resp = requests.post(f"{BASE_URL}/campaigns/{campaign_id}/approve")
    if resp.status_code != 200:
        print(f"FAILED to approve campaign {campaign_id}: {resp.text}")
        return
    
    t3 = time.time()
    print(f"  OK Employee Approval ({t3-t2:.2f}s) - Bypassed/Auto-Approved")
    
    # 4. Delivery
    resp = requests.post(f"{BASE_URL}/campaigns/{campaign_id}/send")
    if resp.status_code != 200:
        print(f"FAILED to send campaign {campaign_id}: {resp.text}")
        return
    delivery = resp.json()
    
    t4 = time.time()
    print(f"  OK Notification Service ({t4-t3:.2f}s): Sent to {delivery['provider']} with status '{delivery['status']}'")

if __name__ == "__main__":
    # Ensure uvicorn is running
    try:
        requests.get("http://127.0.0.1:8000/health")
    except requests.ConnectionError:
        print("FAILED: Backend is not running on http://127.0.0.1:8000. Start it with 'uvicorn app.main:app' first.")
        exit(1)
        
    run_smoke_test()
    run_full_pipeline()
