# Assignment Submission Portal - Jenkins CI (CSC418 Assignment 3)

Flask portal where students submit their name, registration number, assignment title and submission URL.
Every push to GitHub is tested automatically by a Jenkins pipeline that runs on a separate Jenkins Agent container.
The pipeline produces a JSON test report, archives it in Jenkins and sends it to a local report receiver.

Student: FA23-BSE-042

## Architecture

| Component | Name |
|---|---|
| Jenkins Controller container | `fa23-bse-042-jenkins-controller` (0 built-in executors, manages jobs, queue and history) |
| Jenkins Agent container | `fa23-bse-042-jenkins-agent` (1 executor, runs all builds) |
| Agent node name / label | `fa23-bse-042-linux` |
| Pipeline job | `fa23-bse-042-assignment-pipeline` |
| Controller volume | `fa23-bse-042-jenkins-home` |
| Agent workspace volume | `fa23-bse-042-agent-workspace` |
| Docker network | `fa23-bse-042-jenkins-network` |
| Resource limits | Controller 1.5 CPU / 2 GB, Agent 1 CPU / 1 GB |

The controller is configured with Jenkins Configuration as Code (`jenkins/controller/casc.yaml`): built-in executors = 0,
the agent node, and the pipeline job with SCM polling (every minute). The agent connects to the controller over WebSocket.

## Prerequisites

- Docker Desktop (Windows 11, WSL 2 backend) or Docker Engine on Linux
- Python 3.10+ and Git on the host

## 1. Run the application locally

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## 2. Run the tests

```
python -m pytest -v
```

| Test case | Expected result |
|---|---|
| Complete details and valid submission URL | Submission is saved successfully |
| Missing registration number | Submission is rejected |
| Invalid submission URL | Submission is rejected and not saved |

## 3. Start the local report receiver (outside Docker)

```
pip install flask
python receiver\receiver.py
```

Listens on `0.0.0.0:5001`. The agent sends reports to `http://host.docker.internal:5001/report`.
The latest report is saved as `receiver/test-report.json` and every report is kept in `receiver/received/`.
Start the receiver before running the pipeline.

## 4. Start Jenkins (Controller + Agent)

```
docker compose up -d --build
docker ps
```

Open http://localhost:8081. The job `fa23-bse-042-assignment-pipeline` is created automatically and polls GitHub every minute.

## 5. Pipeline stages (Jenkinsfile)

1. Checkout - source revision that triggered the build
2. Environment Check - job name, build number, agent name
3. Install Dependencies - Python virtual environment + requirements
4. Test - pytest with JUnit XML output (a failing test marks the build FAILED, later stages still run)
5. Generate Report - `scripts/generate_report.py` builds `reports/test-report.json` from the real test results
6. Archive Artifacts - JUnit results and `reports/**` saved in Jenkins
7. Send Report - `scripts/send_report.py` posts the JSON report to the receiver (also for failed builds)

## 6. Useful commands

```
docker stats fa23-bse-042-jenkins-controller fa23-bse-042-jenkins-agent
docker stop fa23-bse-042-jenkins-agent
docker start fa23-bse-042-jenkins-agent
docker exec fa23-bse-042-jenkins-agent ls /home/jenkins/agent/workspace
docker compose down
```

Note: Jenkins runs with security disabled because it is only bound to `127.0.0.1:8081` (port 8080 is used by another Jenkins on this PC) for this local lab setup.

## Project structure

| Path | Purpose |
|---|---|
| `app.py`, `templates/`, `static/` | Flask application |
| `tests/test_portal.py` | Automated test cases |
| `receiver/receiver.py` | Local Flask report receiver (port 5001) |
| `scripts/generate_report.py` | Builds the JSON report from JUnit XML |
| `scripts/send_report.py` | Sends the JSON report to the receiver |
| `Jenkinsfile` | Pipeline definition |
| `docker-compose.yml` | Controller and Agent containers, volumes, network, limits |
| `jenkins/controller/` | Controller image (plugins + Configuration as Code) |
| `jenkins/agent/` | Agent image (Python + inbound agent) |
