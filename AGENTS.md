# AGENTS.md — TaskFlow SQE Assignment 3

This repository is the group submission for **SE3002 Software Quality Engineering, Assignment 3**.
This file is read by OpenCode. It tells the agent **which member it is working for**, what that
member owns, and what must not be touched.

## Team members

| # | Name | Role | Assigned branch | Tasks |
|---|---|---|---|---|
| 1 | **Saif ur Rehman** | Black-box & white-box test lead | `feature/blackbox-whitebox-testing` | Task 1, Task 2, Task 3 |
| 2 | **Haris Malik** | Automation engineer (UI + API) | `feature/selenium-postman-automation` | Task 4, Task 5 |
| 3 | **Gulam Muhammad** | Performance, documentation & integration lead | `feature/jmeter-performance-and-report` | Task 6, Task 7, Task 8 |

The application is **TaskFlow**: Flask 3.1 + SQLite, with registration/login, account lockout,
task CRUD, search/filtering, approval/capacity policy and a REST API. The full report is in
`report/SQE_Assignment_3_Completed_Report.docx` / `.pdf`.

---

## 1. First action in every OpenCode session

1. Read this file and `TEAM_ROLES.md` before editing anything.
2. Run `git config user.name` and `git branch --show-current`.
3. Match the person to one of the three members above.
   - If the name is not recognized, **ask exactly**:
     > Which member are you: 1) Saif ur Rehman, 2) Haris Malik, or 3) Gulam Muhammad?
   - Do not guess and do not work for more than one member in the same session.
4. Switch to that member's assigned branch:
   ```bash
   git switch feature/blackbox-whitebox-testing        # Saif
   git switch feature/selenium-postman-automation      # Haris
   git switch feature/jmeter-performance-and-report    # Gulam
   ```
5. If the working tree has uncommitted changes, stop and ask whether to keep, stash or discard
   them before switching branches.

## 2. Shared rules for all members

- Work only inside your **owned paths** (listed in your member section). Do not edit another
  member's files unless that member explicitly asks you to.
- Never commit `.venv/`, `node_modules/`, `.tools/`, `app/taskflow.db`, `team.env`, `*.log`
  (except `selenium_tests/selenium_execution.log`) or other generated secrets.
- Run the relevant verification commands before committing. Report the actual output, not an
  assumption.
- Use conventional commits: `test(scope): ...`, `fix(scope): ...`, `docs(scope): ...`,
  `perf(scope): ...`, `chore(scope): ...`.
- Do not amend, rebase, force-push or rewrite another member's commits.
- Do not push to GitHub or open PRs unless the member explicitly asks.
- If you find a real defect, do not silently change application behaviour. Document it and ask
  the member before creating a `fix/...` branch. The two known defects are DEF-01 (title max
  length) and DEF-02 (unescaped `%` in search).
- Keep evidence in the repository: results JSON, screenshots, logs and command output.
- The report generator is `scripts/generate_report.py`; only Gulam's section may change it.

## 3. Common setup (all members)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm install
```

Start the app in a separate terminal:

```bash
cd app
TASKFLOW_SECRET=sqe-taskflow-dev-key PORT=5050 ../.venv/bin/python app.py
```

Health check: `curl http://127.0.0.1:5050/api/health`.

---

## 4. Member 1 — Saif ur Rehman

**Role:** Black-box & white-box test lead
**Branch:** `feature/blackbox-whitebox-testing`
**Tasks:** Task 1 (35), Task 2 (10), Task 3 (10)

### Owned paths

- `tests/` (all files)
- `report/diagrams/cfg.svg`, `report/diagrams/cfg.png`
- `report/diagrams/state_transition.svg`, `report/diagrams/state_transition.png`
- `report/screenshots/def01_*`, `report/screenshots/def02_*`
- `report/screenshots/tc09_*`, `report/screenshots/tc12_*`
- `tests/blackbox_results.json`

### What to do

- Maintain the 14 black-box test cases covering all six techniques: equivalence partitioning,
  boundary value analysis, decision-table testing, state-transition testing, scenario-based
  testing and error guessing.
- Maintain the 8 basis-path white-box tests for
  `app/logic.py::compute_sprint_workload`; V(G) = 8.
- Keep the CFG and account state-transition diagrams consistent with the code.
- Execute the cases and record actual results/Pass-Fail status.
- Keep defect evidence for DEF-01 and DEF-02 with reproduction steps.

### Commands

```bash
# Fresh database is required for the fixed username alex_dev
# Stop the server, delete app/taskflow.db, restart the app, then:
.venv/bin/python tests/test_whitebox.py          # expect 8/8 pass
node tests/execute_blackbox_cases.js             # expect 12 pass, 2 known defects

# defects are saved to report/screenshots/ and tests/blackbox_results.json
```

### Definition of done

- [ ] 14 test cases designed and traceable to the six techniques.
- [ ] `test_whitebox.py` passes 8/8.
- [ ] Black-box results JSON is current.
- [ ] Any changed diagram/image is reflected in the final report.
- [ ] Commit contains only Task 1–3 evidence.

---

## 5. Member 2 — Haris Malik

**Role:** Automation engineer (Selenium UI + Postman/Newman API)
**Branch:** `feature/selenium-postman-automation`
**Tasks:** Task 4 (15), Task 5 (10)

### Owned paths

- `selenium_tests/` (all files, including screenshots and execution log)
- `postman/` (collection and `newman_results.json`)

### What to do

- Maintain at least four automated Selenium scenarios from Task 1, with positive and negative
  cases, explicit waits, assertions, screenshots and a timestamped log.
- Maintain the Postman collection with at least four requests across GET, POST, PUT and DELETE,
  at least one negative case, status-code assertions and response-field validation.
- Re-run the suites after any application change and update the committed evidence.

### Commands

```bash
node selenium_tests/run_tests.js      # expect 4/4 pass
npm run test:api                      # expect 7 requests, 14 assertions, 0 failures
```

### Definition of done

- [ ] Selenium suite passes 4/4 and screenshots are refreshed.
- [ ] `selenium_tests/selenium_execution.log` is committed.
- [ ] Newman reports 7 requests / 14 assertions / 0 failures.
- [ ] Collection uses `{{base_url}}` and variables correctly; no hard-coded task IDs.
- [ ] Commit contains only Task 4–5 artifacts.

---

## 6. Member 3 — Gulam Muhammad

**Role:** Performance, documentation & integration lead
**Branch:** `feature/jmeter-performance-and-report`
**Tasks:** Task 6 (10), Task 7 (5), Task 8 (5)

### Owned paths

- `jmeter/` (plan, JTL results, HTML dashboards)
- `report/diagrams/performance_comparison.svg`, `.png`
- `report/SQE_Assignment_3_Completed_Report.docx`, `.pdf`
- `README.md`, `TEAM_ROLES.md`, `PULL_REQUESTS.md`
- `scripts/generate_report.py`, `scripts/team_setup.sh`
- `AGENTS.md`

### What to do

- Maintain the JMeter plan for `GET /api/tasks` with two configurations: 5 and 20 virtual
  users, keeping loops, ramp-up and assertions identical.
- Report average response time, throughput and error rate, and explain the change.
- Keep the final report, README and team/PR documents complete and accurate.
- As integration owner, merge feature branches into `main` with `--no-ff` after review.
- Never test against a remote or third-party system; the JMeter target is local only.

### Commands

```bash
# 5 users
.tools/apache-jmeter-5.6.3/bin/jmeter -n -t jmeter/TaskFlow_LoadTest.jmx \
  -Jthreads=5 -Jloops=200 -Jrampup=2 \
  -l jmeter/results_5users.jtl -e -o jmeter/report_5users

# 20 users (all other settings unchanged)
.tools/apache-jmeter-5.6.3/bin/jmeter -n -t jmeter/TaskFlow_LoadTest.jmx \
  -Jthreads=20 -Jloops=200 -Jrampup=2 \
  -l jmeter/results_20users.jtl -e -o jmeter/report_20users

# regenerate the report after any result/doc change
.venv/bin/python scripts/generate_report.py
libreoffice --headless --convert-to pdf --outdir report \
  report/SQE_Assignment_3_Completed_Report.docx
```

### Definition of done

- [ ] Both JMeter runs completed with 0% errors and current JTL/HTML results.
- [ ] Performance comparison table and chart match the raw results.
- [ ] Report DOCX and PDF are regenerated and 26 pages render correctly.
- [ ] README setup/test commands still work from a clean checkout.
- [ ] `git log --graph --oneline --all` shows the three feature branches and merges.

---

## 7. Prompt each member can give OpenCode

Paste the matching line when starting a session:

- **Saif:** `I am Saif ur Rehman. Read AGENTS.md, switch to feature/blackbox-whitebox-testing, and continue Task 1–3. Do not touch other members' files.`
- **Haris:** `I am Haris Malik. Read AGENTS.md, switch to feature/selenium-postman-automation, and continue Task 4–5. Do not touch other members' files.`
- **Gulam:** `I am Gulam Muhammad. Read AGENTS.md, switch to feature/jmeter-performance-and-report, and continue Task 6–8. Do not touch other members' files.`

If the agent cannot identify the member, it must ask the three-name question above instead of
guessing.
