import os
import csv
from typing import Optional, Dict
from app.config import settings

class DemoContactService:
    def __init__(self):
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
        self._contacts_file = os.path.join(root_dir, "Demo-Data", "demo_contacts.csv")
        self._example_file = os.path.join(root_dir, "Demo-Data", "demo_contacts.example.csv")

    def get_contact(self, customer_id: str) -> Optional[Dict[str, str]]:
        target_file = self._contacts_file if os.path.exists(self._contacts_file) else self._example_file
        if os.path.exists(target_file):
            try:
                with open(target_file, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row.get("customer_id") == customer_id:
                            return {
                                "customer_id": row["customer_id"],
                                "email": row.get("email", f"demo_{customer_id.lower()}@example.com"),
                                "phone": row.get("phone", f"+91987654{customer_id[1:]}"),
                                "is_demo": row.get("is_demo", "true").lower() == "true"
                            }
            except Exception:
                pass

        # Safe mock delivery fallback for normal mode / tests (Never uses synthetic customer360 display values)
        clean_id = customer_id.lower()
        return {
            "customer_id": customer_id,
            "email": f"delivery_{clean_id}@mock-finzo-bank.com",
            "phone": "+919876543210",
            "is_demo": False
        }

    def is_customer_whitelisted(self, customer_id: str) -> bool:
        if not settings.DEMO_MODE:
            return True
        return customer_id in settings.DEMO_ALLOWED_CUSTOMERS

demo_contact_service = DemoContactService()
