import json
import sys
import urllib.request

report_path = sys.argv[1] if len(sys.argv) > 1 else "reports/test-report.json"
url = sys.argv[2] if len(sys.argv) > 2 else "http://host.docker.internal:5001/report"

with open(report_path, "rb") as f:
    body = f.read()

request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(request, timeout=15) as response:
    print(f"Report sent to {url} - HTTP {response.status}")
    print(json.loads(response.read().decode("utf-8")))
