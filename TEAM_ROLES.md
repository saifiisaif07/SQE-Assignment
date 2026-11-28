# TEAM ROLES — TaskFlow SQE Assignment 3

> **Before you submit:** fill in the names below. You can either edit the table by hand or run
> `bash scripts/team_setup.sh`, which asks for the three names, student IDs and GitHub usernames,
> writes them into this file, and creates `team.env` for regenerating the report with real names.

## 1. Who is on the team?

| Member | Full name | Student ID | GitHub username | Assigned branch |
|---|---|---|---|---|
| Member 1 | `{{MEMBER1_NAME}}` | `{{MEMBER1_ID}}` | `{{MEMBER1_GITHUB}}` | `feature/blackbox-whitebox-testing` |
| Member 2 | `{{MEMBER2_NAME}}` | `{{MEMBER2_ID}}` | `{{MEMBER2_GITHUB}}` | `feature/selenium-postman-automation` |
| Member 3 | `{{MEMBER3_NAME}}` | `{{MEMBER3_ID}}` | `{{MEMBER3_GITHUB}}` | `feature/jmeter-performance-and-report` |

**Questions the team must answer before starting**

1. What is each member's full name and student ID?
2. What is each member's GitHub username (for the contribution graph and PR review)?
3. Who will review each pull request? (Suggested: 1 → 3, 2 → 1, 3 → 2.)
4. Who is the integration owner who merges to `main` and tags the submission?

---

## 2. Work distribution

| Member | Role | Primary tasks | Marks | Owned files / artifacts |
|---|---|---|---|---|
| **Member 1** | **Black-Box & White-Box Test Lead** | Task 1 (test scenarios, EP, BVA, decision table, state transition, scenario, error guessing), Task 2 (CFG, cyclomatic complexity, basis paths), Task 3 (execution + defect reports) | 35 + 10 + 10 = **55** | `tests/`, `report/diagrams/`, `report/screenshots/def*.png`, `report/screenshots/tc09*.png`, `report/screenshots/tc12*.png`, `tests/blackbox_results.json` |
| **Member 2** | **Automation Engineer (UI + API)** | Task 4 (Selenium WebDriver JS suite), Task 5 (Postman/Newman collection) | 15 + 10 = **25** | `selenium_tests/`, `postman/`, `selenium_tests/screenshots/`, `selenium_tests/selenium_execution.log`, `postman/newman_results.json` |
| **Member 3** | **Performance, Documentation & Integration Lead** | Task 6 (JMeter plan + 5/20-user runs), Task 7 (Git/GitHub integration, README, PRs), Task 8 (final summary, report assembly/PDF) | 10 + 5 + 5 = **20** | `jmeter/`, `report/SQE_Assignment_3_Completed_Report.docx`, `report/SQE_Assignment_3_Completed_Report.pdf`, `README.md`, `PULL_REQUESTS.md`, `report/diagrams/performance_comparison.*` |

> The task split is deliberately balanced by **effort**, not only by marks: Members 1 and 2 produce
> the raw evidence (screenshots, logs, JSON results), while Member 3 integrates the report and
> performance results. Every member must still read and approve the final PDF.

---

## 3. Branch-to-work mapping

| Branch | Created from | Owner | Work committed on the branch |
|---|---|---|---|
| `main` | — | Integration owner (Member 3) | Application source, README, team docs, merged deliverables |
| `feature/blackbox-whitebox-testing` | `main` | Member 1 | 14 black-box test cases, 8 white-box basis-path tests, CFG and state diagrams, defect evidence |
| `feature/selenium-postman-automation` | `main` | Member 2 | Selenium JS suite (4 automated cases), Postman collection (7 requests / 14 assertions), Newman results |
| `feature/jmeter-performance-and-report` | `main` | Member 3 | JMeter plan, 5-user and 20-user results, performance chart, final report DOCX/PDF |

Each branch is merged into `main` through a pull request. The PR descriptions and reviewer
assignments are recorded in [`PULL_REQUESTS.md`](PULL_REQUESTS.md).

---

## 4. Git workflow (for the team)

```bash
# 1. Clone the repository and create your branch
git clone <GITHUB_REPOSITORY_URL>
cd <repository>
git switch -c feature/<your-area>        # use the branch name in the table above

# 2. Work only inside your owned files, then commit with a meaningful message
git add <your-files>
git commit -m "test(blackbox): add 14 EP/BVA/DT/ST/scenario/error-guessing cases"

# 3. Push and open a pull request against main
git push -u origin feature/<your-area>
# On GitHub: Compare & pull request -> assign the reviewer from section 1 -> request review

# 4. After approval, the integration owner merges with a merge commit (no squash)
git switch main
git pull --ff-only
git merge --no-ff feature/<your-area> -m "merge: <area> (PR #N)"
```

**Commit message convention:** `type(scope): summary` where `type` is one of
`test`, `feat`, `fix`, `docs`, `perf`, `chore`. Example:
`test(selenium): automate registration, lockout and task CRUD flows`.

**PR checklist (paste into every PR)**

- [ ] My branch is up to date with `main`.
- [ ] All commands in the README still run on a clean checkout.
- [ ] New/changed tests pass locally and the output is committed.
- [ ] Screenshots/logs are in the correct folder and referenced by the report.
- [ ] Another member reviewed the diff (reviewer from section 1).
- [ ] No secrets, virtual environments, `node_modules` or `.db` files are committed.

---

## 5. Contribution evidence

Add the GitHub links after pushing:

| Member | Branch | Pull request | Review approved by |
|---|---|---|---|
| `{{MEMBER1_NAME}}` | `feature/blackbox-whitebox-testing` | `{{MEMBER1_PR_URL}}` | `{{MEMBER3_NAME}}` |
| `{{MEMBER2_NAME}}` | `feature/selenium-postman-automation` | `{{MEMBER2_PR_URL}}` | `{{MEMBER1_NAME}}` |
| `{{MEMBER3_NAME}}` | `feature/jmeter-performance-and-report` | `{{MEMBER3_PR_URL}}` | `{{MEMBER2_NAME}}` |

The local repository already contains three feature branches and merge commits so that the
contribution history is visible with `git log --graph --oneline --all`.
