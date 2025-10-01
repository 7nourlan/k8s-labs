import os, sys, json, datetime, time
import requests

base = os.environ.get("HISTORY_SERVER_URI")
if not base:
    print("HISTORY_SERVER_URI env not set", file=sys.stderr)
    sys.exit(1)

tomorrow = (datetime.date.today() + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
url = f"{base.rstrip('/')}/api/prices?day={tomorrow}"

now = int(time.time())
payload = [
  {"estonian_time": f"{tomorrow}T00:00:00+03:00", "price": 5.01, "timestamp": now},
  {"estonian_time": f"{tomorrow}T01:00:00+03:00", "price": 3.21, "timestamp": now+3600},
]

r = requests.post(url, json=payload, timeout=30)
print("POST", url, "->", r.status_code, r.text)
