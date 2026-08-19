import io
import sys
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

cloud_name = "ditubksgl"
public_ids = {
    "P001": "P001_gvb0u2",
    "P002": "P002_bjg2tj",
    "P003": "P003_qhlhcs",
    "P004": "P004_dp4e2l",
    "P005": "P005_s5aont",
    "P006": "P006_ltbyoj",
    "P007": "P007_zunwmx",
    "P008": "P008_qfrcc4",
    "P009": "P009_qvmqd1",
    "P010": "P010_kirvja",
}

print("Testing Cloudinary f_auto,q_auto URLs for all 10 products:")
for pcode, pid in public_ids.items():
    url = f"https://res.cloudinary.com/{cloud_name}/image/upload/f_auto,q_auto/{pid}.png"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; GoogleImageProxy)"})
        with urllib.request.urlopen(req) as resp:
            ct = resp.headers.get("Content-Type")
            cl = resp.headers.get("Content-Length")
            print(f"  {pcode} ({pid}): Status={resp.status}, Content-Type={ct}, Length={cl} bytes")
    except Exception as e:
        print(f"  {pcode} ({pid}): ERROR {e}")
