import io
import sys
import urllib.request

# Ensure UTF-8 stdout encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

urls = [
    "https://res.cloudinary.com/ditubksgl/image/upload/P001_gvb0u2.png",
    "https://res.cloudinary.com/ditubksgl/image/upload/P001_gvb0u2",
    "https://res.cloudinary.com/ditubksgl/image/upload/f_auto,q_auto/P001_gvb0u2.png",
    "https://res.cloudinary.com/ditubksgl/image/upload/f_auto,q_auto/P001_gvb0u2",
    "https://res.cloudinary.com/ditubksgl/image/upload/f_auto,q_auto,w_600/P001_gvb0u2.png",
    "https://res.cloudinary.com/ditubksgl/image/upload/c_scale,w_600/P001_gvb0u2.png",
    "https://res.cloudinary.com/ditubksgl/image/upload/f_png,q_auto,w_600/P001_gvb0u2.png",
]

user_agents = [
    ("Standard", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"),
    ("GoogleImageProxy", "Mozilla/5.0 (compatible; GoogleImageProxy)"),
    ("Googlebot-Image", "Googlebot-Image/1.0"),
]

for url in urls:
    print("=" * 60)
    print("Testing URL:", url)
    for ua_name, ua in user_agents:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": ua})
            with urllib.request.urlopen(req) as resp:
                ct = resp.headers.get("Content-Type")
                cl = resp.headers.get("Content-Length")
                cors = resp.headers.get("Access-Control-Allow-Origin")
                server = resp.headers.get("Server")
                print(f"  [{ua_name}] Status: {resp.status}, Content-Type: {ct}, Length: {cl}, CORS: {cors}, Server: {server}")
        except Exception as e:
            print(f"  [{ua_name}] ERROR: {e}")
