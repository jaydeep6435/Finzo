import urllib.request
import json
import sqlite3

def run():
    c = sqlite3.connect('banking_platform.db').cursor()
    # Get current campaigns for C10872
    res = c.execute("SELECT campaign_id, status FROM campaign_history WHERE customer_id='C10872'").fetchall()
    print("Previous Campaigns:", res)
    prev_camp_id = res[-1][0] if res else None
    
    if prev_camp_id:
        dr = c.execute(f"SELECT message_id FROM delivery_records WHERE campaign_id='{prev_camp_id}'").fetchone()
        print("Previous Delivery ID (message_id):", dr[0] if dr else None)
    
    print("\nExecuting manual dispatch for C10872 (Segment 2, P010, email)...\n")
    
    payload = json.dumps({
        "product_id": "P010",
        "channel": "email",
        "segment_id": 2,
        "is_demo_only": True,
        "dispatch_mode": "manual",
        "tone": "professional"
    }).encode('utf-8')
    
    req = urllib.request.Request("http://localhost:8000/api/v1/campaigns/dispatch-cohort", data=payload, headers={'Content-Type': 'application/json'})
    
    try:
        resp = urllib.request.urlopen(req)
        data = json.loads(resp.read())
        print("Response:", data['status'], data['message'])
    except Exception as e:
        print("Error:", e)
        return
        
    print("\nFetching updated records...\n")
    res_new = c.execute("SELECT campaign_id, status FROM campaign_history WHERE customer_id='C10872'").fetchall()
    print("All Campaigns:", res_new)
    new_camp_id = res_new[-1][0] if res_new else None
    
    if new_camp_id:
        dr_new = c.execute(f"SELECT message_id, status FROM delivery_records WHERE campaign_id='{new_camp_id}'").fetchone()
        print(f"New Campaign ID: {new_camp_id}")
        print(f"New Delivery Status: {dr_new[1] if dr_new else None}")
        print(f"New SendGrid Message ID: {dr_new[0] if dr_new else None}")

run()
