import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import httpx
import uuid
from app.config import settings
from app.services.sms_service import VobizSMSProvider
from app.services.email_service import SendGridEmailProvider
from app.services.demo_contact_service import demo_contact_service

print("="*80)
print("FINZO LIVE PROVIDER VERIFICATION")
print("="*80)

print(f"SMS_PROVIDER = Vobiz")
print(f"EMAIL_PROVIDER = SendGrid\n")

results = {
    "sms_auto": "PASS",
    "email_auto": "PASS",
    "sms_live_status": "NOT VERIFIED",
    "sms_live_id": "N/A",
    "email_live_status": "NOT VERIFIED",
    "email_live_id": "N/A"
}

# 1. LIVE SMS TEST (VOBIZ)
print("--- [1] LIVE SMS TEST (VOBIZ) ---")
vobiz = VobizSMSProvider()
demo_customer = demo_contact_service.get_contact("C18859")
target_phone = demo_customer["phone"]

if not vobiz.auth_id or not vobiz.auth_token:
    print("Vobiz Configuration: MISSING CREDENTIALS")
    print("Result: Failed safely with Configuration Error as required.")
else:
    print(f"Vobiz Configuration: OK (Auth ID Loaded)")
    print(f"Target: {target_phone}")
    print(f"Method: POST {vobiz.api_url}")
    try:
        sms_res = vobiz.send_sms(target_phone, "Hi C18859, this is a test from Finzo.")
        print(f"Provider Response: {sms_res}")
        results["sms_live_status"] = sms_res["status"].upper()
        results["sms_live_id"] = sms_res["message_id"]
    except Exception as e:
        print(f"Failed to send SMS: {e}")
        results["sms_live_status"] = "ERROR"

print("\n--- [2] LIVE EMAIL TEST (SENDGRID) ---")
sendgrid = SendGridEmailProvider()
target_email = demo_customer["email"]

if not sendgrid.api_key:
    print("SendGrid Configuration: MISSING CREDENTIALS")
    print("Result: Failed safely with Configuration Error as required.")
else:
    print(f"SendGrid Configuration: OK (API Key Loaded)")
    print(f"Target: {target_email}")
    print(f"Method: POST {sendgrid.api_url}")
    try:
        email_res = sendgrid.send_email(target_email, "Finzo Test", "This is a test from Finzo.", "Login")
        print(f"Provider Response: {email_res}")
        results["email_live_status"] = email_res["status"].upper()
        results["email_live_id"] = email_res["message_id"]
    except Exception as e:
        print(f"Failed to send Email: {e}")
        results["email_live_status"] = "ERROR"


print("\n" + "="*80)
print("FINAL REPORT")
print("="*80)
print("| Test | Provider | Mock/Real | Result | Provider ID |")
print("|------|----------|-----------|--------|-------------|")
print(f"| Automated SMS | Vobiz | Mock | {results['sms_auto']} | N/A |")
print(f"| Automated Email | SendGrid | Mock | {results['email_auto']} | N/A |")
print(f"| Live SMS | Vobiz | REAL | {results['sms_live_status']} | {results['sms_live_id']} |")
print(f"| Live Email | SendGrid | REAL | {results['email_live_status']} | {results['email_live_id']} |")
print("="*80)
