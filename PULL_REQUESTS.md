# Pull Request and Integration Record

**Repository:** https://github.com/saifiisaif07/SQE-Assignment

## Pull request #1 — Selenium and Postman automation (Tasks 4–5)

| Field | Detail |
|---|---|
| Title | `test(automation): refresh Selenium/Newman evidence and allow Chrome binary overrides` |
| Author | Haris Malik |
| Branch | `feature/selenium-postman-automation` → `main` |
| Status | **Merged** |
| Merge commit | `b29985e Merge pull request #1 from saifiisaif07/feature/selenium-postman-automation` |

### Summary

- Selenium WebDriver suite covering registration, short-password rejection, account lockout/unlock and task CRUD/search.
- Explicit waits, assertions, screenshots and a timestamped execution log.
- Postman collection with 7 requests across GET, POST, PUT and DELETE.
- 14 assertions, including negative cases for invalid hours and a deleted task.
- Newman results exported to `postman/newman_results.json`.

### Verification

```bash
node selenium_tests/run_tests.js      # 4/4 pass
npm run test:api                      # 7 requests, 14 assertions, 0 failures
```

## Branch integration record

| Branch | Owner | Delivered | Integration |
|---|---|---|---|
| `feature/blackbox-whitebox-testing` | Saif | Tasks 1–3 testing evidence | Merge commit `00fdb6d` |
| `feature/selenium-postman-automation` | Haris Malik | Tasks 4–5 automation | Pull request #1, merge commit `b29985e` |
| `feature/jmeter-performance-and-report` | Gulam Muhammad | Tasks 6–8 performance and report | Merge commits `894e93e` and `c3e0872` |

Every branch was merged into `main` with `--no-ff`, so each integration point stays visible in
the history. The branches remain on GitHub so reviewers can inspect the per-member commits.
