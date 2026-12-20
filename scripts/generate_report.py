import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

junit_path = sys.argv[1] if len(sys.argv) > 1 else "reports/junit.xml"
out_path = sys.argv[2] if len(sys.argv) > 2 else "reports/test-report.json"

tests = []
if os.path.exists(junit_path):
    root = ET.parse(junit_path).getroot()
    for case in root.iter("testcase"):
        status = "passed"
        message = ""
        for tag in ("failure", "error"):
            node = case.find(tag)
            if node is not None:
                status = "failed"
                message = (node.get("message") or "").strip()
        if case.find("skipped") is not None:
            status = "skipped"
        tests.append({
            "name": case.get("name"),
            "classname": case.get("classname"),
            "time_seconds": float(case.get("time") or 0),
            "status": status,
            "message": message,
        })

passed = sum(1 for t in tests if t["status"] == "passed")
failed = sum(1 for t in tests if t["status"] == "failed")
skipped = sum(1 for t in tests if t["status"] == "skipped")

report = {
    "project": "Assignment Submission Portal",
    "student_reg_no": "FA23-BSE-042",
    "job_name": os.environ.get("JOB_NAME", "local"),
    "build_number": os.environ.get("BUILD_NUMBER", "0"),
    "agent_name": os.environ.get("NODE_NAME", "local"),
    "git_commit": os.environ.get("GIT_COMMIT", ""),
    "build_url": os.environ.get("BUILD_URL", ""),
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "summary": {
        "total": len(tests),
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "result": "PASSED" if tests and failed == 0 else "FAILED",
    },
    "tests": tests,
}

os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print(json.dumps(report["summary"], indent=2))
