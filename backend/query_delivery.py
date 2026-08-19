import urllib.request
import json
import sqlite3

req = urllib.request.urlopen("http://localhost:8000/api/v1/campaigns")
campaigns = json.loads(req.read())

c = sqlite3.connect('banking_platform.db').cursor()
dr = c.execute("SELECT campaign_id, status, message_id FROM delivery_records").fetchall()
del_map = {row[0]: (row[1], row[2]) for row in dr}

custs = ['C18859', 'C25828', 'C12344', 'C18659', 'C1109', 'C13639', 'C12211']
emails = {
    'C18859': 'harshpatil2519@gmail.com', 'C25828': 'gaikwadvedant@gmail.com',
    'C12344': 'project643512@gmail.com', 'C18659': 'shivanjaligangurde13@gmail.com',
    'C1109': 'sikchi17@gmail.com', 'C13639': 'ketant07012004@gmail.com',
    'C12211': 'jaydeepdongre64@gmail.com'
}

for c in campaigns:
    cid = c['customer_id']
    if cid in custs:
        camp_id = c['campaign_id']
        delivery_info = del_map.get(camp_id, ("N/A", "N/A"))
        print(f"{cid} | {emails[cid]} | {c.get('original_channel')} | {c.get('execution_channel')} | {c.get('product_name')} | Yes | {delivery_info[1]} | {delivery_info[0]}")
        custs.remove(cid)
