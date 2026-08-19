import sqlite3
import os
import csv

emails = {
    'C18859': 'harshpatil2519@gmail.com',
    'C25828': 'gaikwadvedant@gmail.com',
    'C12344': 'project643512@gmail.com',
    'C18659': 'shivanjaligangurde13@gmail.com',
    'C1109':  'sikchi17@gmail.com',
    'C13639': 'ketant07012004@gmail.com',
    'C12211': 'jaydeepdongre64@gmail.com',
    'C10872': 'harshpatil027@gmail.com'
}

# Update Database
conn = sqlite3.connect('e:/Finzo/backend/banking_platform.db')
c = conn.cursor()

for cid, email in emails.items():
    c.execute("UPDATE customer_360 SET email = ? WHERE customer_id = ?", (email, cid))

conn.commit()

# Query DB
print("Database Updated:")
for row in c.execute("SELECT customer_id, email FROM customer_360 WHERE customer_id IN ('C18859', 'C25828', 'C12344', 'C18659', 'C1109', 'C13639', 'C12211', 'C10872')"):
    print(row)

conn.close()

# Update demo_contacts.csv
demo_csv_path = 'e:/Finzo/Demo-Data/demo_contacts.csv'
example_csv_path = 'e:/Finzo/Demo-Data/demo_contacts.example.csv'

# Read example first
contacts = []
with open(example_csv_path, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['customer_id'] in emails:
            row['email'] = emails[row['customer_id']]
        contacts.append(row)

with open(demo_csv_path, 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['customer_id', 'email', 'phone', 'is_demo'])
    writer.writeheader()
    writer.writerows(contacts)

print(f"Updated {demo_csv_path}")
