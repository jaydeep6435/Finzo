import sqlite3
c = sqlite3.connect('banking_platform.db').cursor()
res = c.execute("SELECT customer_id, email FROM customer_360 WHERE customer_id IN ('C18859', 'C25828', 'C12344', 'C18659', 'C1109', 'C13639', 'C12211', 'C10872')").fetchall()
for r in res:
    print(r)
