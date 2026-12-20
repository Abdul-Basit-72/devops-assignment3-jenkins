import json
import os
from datetime import datetime
from urllib.parse import urlparse

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
app.config["DATA_FILE"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "submissions.json")

REQUIRED_FIELDS = {
    "name": "Student name",
    "reg_no": "Registration number",
    "title": "Assignment title",
    "url": "Submission URL",
}


def load_submissions():
    path = app.config["DATA_FILE"]
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_submission(entry):
    submissions = load_submissions()
    submissions.append(entry)
    with open(app.config["DATA_FILE"], "w", encoding="utf-8") as f:
        json.dump(submissions, f, indent=2)


def is_valid_url(url):
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and "." in parsed.netloc and " " not in url


def validate(form):
    errors = []
    for field, label in REQUIRED_FIELDS.items():
        if not form.get(field, "").strip():
            errors.append(f"{label} is required.")
    url = form.get("url", "").strip()
    if url and not is_valid_url(url):
        errors.append("Submission URL is invalid. Use a full link starting with http:// or https://.")
    return errors


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        form = {key: request.form.get(key, "").strip() for key in REQUIRED_FIELDS}
        errors = validate(form)
        if errors:
            return render_template("index.html", errors=errors, form=form,
                                   submissions=load_submissions()), 400
        form["submitted_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        save_submission(form)
        return redirect(url_for("index", success=1))

    return render_template("index.html", errors=[], form={},
                           submissions=load_submissions(),
                           success=request.args.get("success"))


if __name__ == "__main__":
    app.run(debug=True)