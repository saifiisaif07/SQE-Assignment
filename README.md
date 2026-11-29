# TaskFlow — SE3002 Software Quality Engineering Assignment 3

TaskFlow is a small Flask + SQLite task-management web application built for the SQE
Assignment 3. Repository: <https://github.com/saifiisaif07/SQE-Assignment>. It supports user registration and login, account lockout/unlock, task CRUD,
search/filtering, a decision-table approval/capacity policy, sprint workload calculation and
a REST API.

This repository contains the full testing package: black-box and white-box tests, Selenium
automation, a Postman/Newman API collection, a JMeter load test, execution evidence, and the
final report.

---

## 1. Team and work split

See [`TEAM_ROLES.md`](TEAM_ROLES.md) for names, roles, branch ownership and the PR review
matrix. In short:

| Name | Role | Branch |
|---|---|---|
| Saif | Black-box & white-box test lead | `feature/blackbox-whitebox-testing` |
| Haris Malik | Automation engineer (Selenium + Postman) | `feature/selenium-postman-automation` |
| Gulam Muhammad | Performance, documentation & integration | `feature/jmeter-performance-and-report` |

> The names are set in `TEAM_ROLES.md` and `team.env`. Add student IDs / GitHub usernames with
> `bash scripts/team_setup.sh` if needed.

---

## 2. Application features

| Feature | Where |
|---|---|
| Registration with username/email/password validation | `/register`, `POST /api/auth/register` |
| Login, 3-strike lockout and unlock | `/login`, `/unlock`, `POST /api/auth/login`, `POST /api/auth/unlock` |
| Task create / update / delete | `/tasks/create`, `/tasks/<id>/update`, `/tasks/<id>/delete`, `POST/PUT/DELETE /api/tasks` |
| Search and filter by status/priority | `GET /` with `?q=&status=&priority=`, `GET /api/tasks` |
| Decision-table approval and capacity flags | `app/logic.py::evaluate_task_policy` |
| Sprint workload computation | `app/logic.py::compute_sprint_workload` |
| Health check | `GET /api/health` |

Demo accounts (created automatically on first run):

| Username | Password | Role |
|---|---|---|
| `demo_user` | `Pass@123` | Member |
| `lead_manager` | `Admin@123` | Manager |

---

## 3. Repository structure

```
app/                          Flask application, templates, static assets, SQLite DB (git-ignored)
tests/
  test_whitebox.py            8 basis-path unit tests for compute_sprint_workload
  execute_blackbox_cases.js   Executes all 14 black-box cases with Selenium
  blackbox_results.json       Generated execution results (committed)
selenium_tests/
  run_tests.js                Task 4 Selenium WebDriver suite (4 automated cases)
  screenshots/                Selenium execution screenshots
  selenium_execution.log      Execution log
postman/
  TaskFlow_API.postman_collection.json
  newman_results.json         Newman execution report
jmeter/
  TaskFlow_LoadTest.jmx       Reusable test plan (threads/loops/ramp-up are properties)
  results_5users.jtl          Raw results, 5 virtual users
  results_20users.jtl         Raw results, 20 virtual users
  report_5users/              JMeter HTML dashboard
  report_20users/             JMeter HTML dashboard
report/
  diagrams/                   CFG, state transition and performance comparison (SVG + PNG)
  screenshots/                Defect and black-box execution screenshots
  SQE_Assignment_3_Completed_Report.docx
  SQE_Assignment_3_Completed_Report.pdf
scripts/
  team_setup.sh               Interactive team-name setup
  generate_report.py          Regenerates the DOCX report from the result files
README.md
TEAM_ROLES.md
PULL_REQUESTS.md
requirements.txt
package.json
```

---

## 4. Prerequisites

- Python 3.11+ (tested with 3.14) and `venv`
- Node.js 18+ and npm
- Chromium + matching `chromedriver` (tested with Chromium 155 on Linux)
- Java 17+ (for JMeter)
- Apache JMeter 5.6.x (the bundled copy `.tools/apache-jmeter-5.6.3` is used below;
  download from <https://jmeter.apache.org/> if it is missing)

---

## 5. Setup

```bash
# Python environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Node dependencies (Selenium + Newman)
npm install
```

### Start the application

```bash
cd app
TASKFLOW_SECRET=sqe-taskflow-dev-key PORT=5050 ../.venv/bin/python app.py
```

The app is available at <http://127.0.0.1:5050>. The SQLite database is created on first
start. To reset test data, stop the server and delete `app/taskflow.db`.

---

## 6. Running the tests

Run the commands from the repository root with the server running on port 5050.

> **Fresh-database note:** `tests/execute_blackbox_cases.js` uses the fixed username
> `alex_dev` for the registration and lockout cases, so run it against a freshly seeded
> database. Stop the server, delete `app/taskflow.db`, restart the app, then run the
> script. The Selenium and Newman suites create unique/cleanup data and can be re-run
> directly.

### Task 1–2 — Black-box and white-box

```bash
# White-box basis paths (8/8 expected)
.venv/bin/python tests/test_whitebox.py

# All 14 black-box cases (12 pass, 2 known defects expected)
node tests/execute_blackbox_cases.js
# writes tests/blackbox_results.json and report/screenshots/*.png
```

### Task 3 — Execution evidence

The execution results are in `tests/blackbox_results.json`; defect screenshots are in
`report/screenshots/`.

### Task 4 — Selenium

```bash
node selenium_tests/run_tests.js
# 4/4 pass; screenshots in selenium_tests/screenshots/, log in selenium_tests/selenium_execution.log
```

### Task 5 — Postman / Newman

```bash
npm run test:api
# or:
npx newman run postman/TaskFlow_API.postman_collection.json \
  --reporters cli,json --reporter-json-export postman/newman_results.json
```

The collection uses `base_url=http://127.0.0.1:5050` and covers GET, POST, PUT and DELETE.

### Task 6 — JMeter

```bash
# 5 concurrent users
.tools/apache-jmeter-5.6.3/bin/jmeter -n -t jmeter/TaskFlow_LoadTest.jmx \
  -Jthreads=5 -Jloops=200 -Jrampup=2 \
  -l jmeter/results_5users.jtl -e -o jmeter/report_5users

# 20 concurrent users (all other settings unchanged)
.tools/apache-jmeter-5.6.3/bin/jmeter -n -t jmeter/TaskFlow_LoadTest.jmx \
  -Jthreads=20 -Jloops=200 -Jrampup=2 \
  -l jmeter/results_20users.jtl -e -o jmeter/report_20users
```

Open `jmeter/report_5users/index.html` and `jmeter/report_20users/index.html` for the
HTML dashboards.

### Regenerate the report

```bash
.venv/bin/pip install python-docx        # one-time: the generator needs python-docx
.venv/bin/python scripts/generate_report.py
# writes report/SQE_Assignment_3_Completed_Report.docx
libreoffice --headless --convert-to pdf --outdir report report/SQE_Assignment_3_Completed_Report.docx
```

The generator reads `team.env` (created by `scripts/team_setup.sh`) if present, otherwise it
uses the default names `Saif`, `Haris Malik` and `Gulam Muhammad`.

---

## 7. Results at a glance

| Area | Result |
|---|---|
| Black-box execution | 14 cases: **12 PASS / 2 FAIL** (defects DEF-01, DEF-02) |
| White-box basis paths | **8/8 PASS**, cyclomatic complexity **V(G) = 8** |
| Selenium automation | **4/4 PASS** (TC-01, TC-02, TC-09/10, TC-11/12) |
| Postman/Newman | **7 requests / 14 assertions / 0 failures** |
| JMeter 5 users | avg **2.27 ms**, throughput **519.8 req/s**, **0%** errors |
| JMeter 20 users | avg **24.79 ms**, throughput **606.1 req/s**, **0%** errors |

### Defects found

| ID | Summary | Severity |
|---|---|---|
| DEF-01 | Task title maximum length (100) is not enforced; a 101-character title is accepted | Medium |
| DEF-02 | Search does not escape SQL `LIKE` wildcards; query `%` returns every task | Low/Medium |

Full details, reproduction steps and screenshots are in the report (Task 3).

---

## 8. Git and GitHub collaboration

The local repository contains `main` plus three feature branches. Each feature branch was
merged with `--no-ff` so the contribution history is preserved:

```bash
git log --graph --oneline --all --decorate
git branch -a
```

To publish and create the real pull requests:

```bash
git remote add origin https://github.com/saifiisaif07/SQE-Assignment.git
git push -u origin main
git push -u origin feature/blackbox-whitebox-testing \
                 feature/selenium-postman-automation \
                 feature/jmeter-performance-and-report
```

Then open three PRs using the descriptions in [`PULL_REQUESTS.md`](PULL_REQUESTS.md).

---

## 9. Submission checklist

- [x] Testing report DOCX + PDF (`report/`)
- [x] Selenium JavaScript sources (`selenium_tests/`)
- [x] Exported Postman collection + Newman results (`postman/`)
- [x] JMeter test plan + results (`jmeter/`)
- [x] GitHub repository link and contribution history (add the remote link above)
- [x] README with setup and execution instructions
- [x] Team roles and PR descriptions (`TEAM_ROLES.md`, `PULL_REQUESTS.md`)

---

## 10. Notes and limitations

- All performance tests were executed against the locally deployed app only.
- The Flask development server is single-process and threaded; it is not a production
  server. The JMeter comparison therefore measures application-level behaviour on this
  machine, not internet-scale capacity.
- Test data is reset by deleting `app/taskflow.db`; the seed script recreates the two demo
  accounts and three sample tasks.
