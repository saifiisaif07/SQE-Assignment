# Pull Request Descriptions

These are the three pull requests used to integrate the assignment work into `main`.
Create them on GitHub with the same titles/bodies if the repository is published.

---

## PR #1 — Black-box and white-box test suite (Task 1–3)

- **Head branch:** `feature/blackbox-whitebox-testing`
- **Base branch:** `main`
- **Author:** Member 1 — Black-Box & White-Box Test Lead
- **Reviewer:** Member 3
- **Labels:** `testing`, `task-1`, `task-2`, `task-3`

### Summary
Adds the complete black-box and white-box evidence for TaskFlow:

- 14 black-box test cases covering equivalence partitioning, boundary value analysis,
  decision-table testing, state-transition testing, scenario-based testing and error guessing.
- CFG, cyclomatic-complexity calculation and 8 basis-path unit tests for
  `compute_sprint_workload`.
- Execution results (`tests/blackbox_results.json`), defect screenshots and the state/CFG diagrams.

### How to verify
```bash
.venv/bin/python tests/test_whitebox.py          # 8/8 pass
node tests/execute_blackbox_cases.js             # 12 pass, 2 known defects
```

### Checklist
- [x] 14 test cases, all six techniques represented
- [x] 8 independent basis paths covered, 8/8 pass
- [x] Defects DEF-01 and DEF-02 documented with screenshots
- [x] No generated DB or dependency folders committed

---

## PR #2 — Selenium and Postman/Newman automation (Task 4–5)

- **Head branch:** `feature/selenium-postman-automation`
- **Base branch:** `main`
- **Author:** Member 2 — Automation Engineer
- **Reviewer:** Member 1
- **Labels:** `automation`, `task-4`, `task-5`

### Summary
- Selenium WebDriver suite in JavaScript automating four Task 1 cases (TC-01, TC-02,
  TC-09/10, TC-11/12) with explicit waits, assertions, screenshots and an execution log.
- Postman collection with 7 requests across GET, POST, PUT and DELETE, 14 assertions,
  positive and negative cases, and HTTP status-code checks.
- Newman JSON results exported to `postman/newman_results.json`.

### How to verify
```bash
node selenium_tests/run_tests.js                 # 4/4 pass, screenshots in selenium_tests/screenshots/
npm run test:api                                 # 7 requests, 14 assertions, 0 failures
```

### Checklist
- [x] Positive and negative UI tests
- [x] Explicit waits (`elementLocated`, `elementIsVisible`, `stalenessOf`)
- [x] At least four HTTP methods covered
- [x] Negative API cases assert 400 and 404
- [x] Execution evidence committed

---

## PR #3 — JMeter performance results, report and integration docs (Task 6–8)

- **Head branch:** `feature/jmeter-performance-and-report`
- **Base branch:** `main`
- **Author:** Member 3 — Performance, Documentation & Integration Lead
- **Reviewer:** Member 2
- **Labels:** `performance`, `documentation`, `task-6`, `task-7`, `task-8`

### Summary
- JMeter test plan for `GET /api/tasks` with 5-user and 20-user runs, assertion on HTTP 200,
  HTML dashboards and raw JTL results.
- Performance comparison table and chart.
- Final report in DOCX and PDF, README with setup/execution instructions, team roles and PR log.

### How to verify
```bash
.tools/apache-jmeter-5.6.3/bin/jmeter -n -t jmeter/TaskFlow_LoadTest.jmx \
  -Jthreads=5  -Jloops=200 -Jrampup=2 -l jmeter/results_5users.jtl  -e -o jmeter/report_5users
.tools/apache-jmeter-5.6.3/bin/jmeter -n -t jmeter/TaskFlow_LoadTest.jmx \
  -Jthreads=20 -Jloops=200 -Jrampup=2 -l jmeter/results_20users.jtl -e -o jmeter/report_20users
```

### Checklist
- [x] Two concurrency configurations (5 and 20 users), all other settings identical
- [x] Average response time, throughput and error rate compared
- [x] Report includes all eight tasks and artifact references
- [x] README allows a clean setup from scratch
