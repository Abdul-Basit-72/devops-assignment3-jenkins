import json
import os
from datetime import datetime

from flask import Flask, jsonify, request

app = Flask(__name__)
BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE, "received")
LATEST = os.path.join(BASE, "test-report.json")


@app.route("/report", methods=["POST"])
def receive_report():
    report = request.get_json(force=True, silent=True)
    if report is None:
        return jsonify({"status": "error", "message": "Body must be JSON"}), 400
    os.makedirs(OUT_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    build = report.get("build_number", "x")
    with open(os.path.join(OUT_DIR, f"build-{build}-{stamp}.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    with open(LATEST, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    summary = report.get("summary", {})
    print(f"[{stamp}] Report received: job={report.get('job_name')} build=#{build} "
          f"passed={summary.get('passed')} failed={summary.get('failed')} result={summary.get('result')}")
    return jsonify({"status": "received", "build_number": build, "summary": summary})


@app.route("/report", methods=["GET"])
def latest_report():
    if not os.path.exists(LATEST):
        return jsonify({"status": "no report received yet"})
    with open(LATEST, encoding="utf-8") as f:
        return jsonify(json.load(f))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
