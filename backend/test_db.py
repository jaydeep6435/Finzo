import sqlalchemy as sa
e = sa.create_engine('sqlite:///banking_platform.db')
try:
    with e.connect() as conn:
        res = conn.execute(sa.text("SELECT campaign_id, customer_id, provider, status, message_id FROM delivery_records WHERE status='sent' AND provider='sendgrid' LIMIT 5"))
        for r in res:
            print(r)
except Exception as ex:
    print(ex)
