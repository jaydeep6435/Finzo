import sqlite3
c = sqlite3.connect('banking_platform.db').cursor()
print(c.execute("SELECT COUNT(*) FROM customer_360 WHERE email NOT LIKE 'test%'").fetchone())
