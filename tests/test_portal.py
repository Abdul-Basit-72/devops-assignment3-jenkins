import json
import pytest

from app import app as flask_app


@pytest.fixture
def client(tmp_path):
    flask_app.config["TESTING"] = True
    flask_app.config["DATA_FILE"] = str(tmp_path / "submissions.json")
    with flask_app.test_client() as client:
        yield client


def saved(tmp_path):
    path = tmp_path / "submissions.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


VALID = {
    "name": "Abdul Basit Khan",
    "reg_no": "FA23-BSE-042",
    "title": "DevOps Assignment 3",
    "url": "https://github.com/Abdul-Basit-72/devops-assignment3-jenkins",
}


def test_valid_submission_is_saved(client, tmp_path):
    response = client.post("/", data=VALID)
    assert response.status_code == 302
    data = saved(tmp_path)
    assert len(data) == 1
    assert data[0]["reg_no"] == "FA23-BSE-042"
    page = client.get("/").get_data(as_text=True)
    assert "DevOps Assignment 3" in page


def test_missing_registration_number_is_rejected(client, tmp_path):
    response = client.post("/", data={**VALID, "reg_no": ""})
    assert response.status_code == 400
    assert "Registration number is required." in response.get_data(as_text=True)
    assert saved(tmp_path) == []


def test_invalid_url_is_rejected_and_not_saved(client, tmp_path):
    response = client.post("/", data={**VALID, "url": "not-a-valid-url"})
    assert response.status_code == 400
    assert "Submission URL is invalid" in response.get_data(as_text=True)
    assert saved(tmp_path) == []
