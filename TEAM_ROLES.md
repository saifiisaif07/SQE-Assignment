# Team Roles and Contributions

**SE3002 Software Quality Engineering — Assignment 3**
**Application:** TaskFlow (Flask + SQLite)
**Repository:** https://github.com/saifiisaif07/SQE-Assignment

## 1. Team members

| Name | Role | Assigned branch | Tasks | Marks |
|---|---|---|---|---|
| **Saif** | Black-box and white-box test lead | `feature/blackbox-whitebox-testing` | Task 1, Task 2, Task 3 | 35 + 10 + 10 = **55** |
| **Haris Malik** | Automation engineer (UI and API) | `feature/selenium-postman-automation` | Task 4, Task 5 | 15 + 10 = **25** |
| **Gulam Muhammad** | Performance, documentation and integration lead | `feature/jmeter-performance-and-report` | Task 6, Task 7, Task 8 | 10 + 5 + 5 = **20** |

## 2. Work breakdown

| Name | Main contributions | Files and artifacts |
|---|---|---|
| **Saif** | 14 black-box test cases covering six techniques; 8 basis-path white-box tests for `compute_sprint_workload`; CFG and account state-transition diagrams; execution results; defects DEF-01 and DEF-02 | `tests/`, `report/diagrams/cfg.*`, `report/diagrams/state_transition.*`, `report/screenshots/def*`, `report/screenshots/tc09*`, `report/screenshots/tc12*`, `tests/blackbox_results.json` |
| **Haris Malik** | Selenium WebDriver suite (4 scenarios); Postman collection (7 requests, 14 assertions); Newman execution evidence | `selenium_tests/`, `postman/`, `selenium_tests/screenshots/`, `selenium_tests/selenium_execution.log`, `postman/newman_results.json` |
| **Gulam Muhammad** | JMeter plan and 5/20-user load runs; performance comparison; final report; README and integration | `jmeter/`, `report/diagrams/performance_comparison.*`, `report/SQE_Assignment_3_Completed_Report.docx`, `report/SQE_Assignment_3_Completed_Report.pdf`, `README.md`, `PULL_REQUESTS.md` |

## 3. Branch history

| Branch | Created from | Owner | Work on the branch | Status |
|---|---|---|---|---|
| `main` | — | Gulam Muhammad | Integrated application, tests, automation, performance results and report | Active |
| `feature/blackbox-whitebox-testing` | `main` | Saif | Task 1–3 testing evidence | Pushed; integrated via merge commit `00fdb6d` |
| `feature/selenium-postman-automation` | `main` | Haris Malik | Task 4–5 automation | Pushed, PR #1 merged |
| `feature/jmeter-performance-and-report` | `main` | Gulam Muhammad | Task 6–8 performance and documentation | Pushed and integrated |

The integrated history is available with:

```bash
git log --graph --oneline --all --decorate
```

## 4. Collaboration workflow

1. Each member worked on the branch assigned in the table above.
2. Changes were committed with descriptive conventional-commit messages.
3. Haris Malik's automation branch was merged through **pull request #1**.
4. The remaining branches were integrated into `main` with merge commits (`--no-ff`) so the contribution history is preserved.
5. The final report was generated from the integrated `main` branch using the committed evidence.

The pull-request record is in [`PULL_REQUESTS.md`](PULL_REQUESTS.md).
