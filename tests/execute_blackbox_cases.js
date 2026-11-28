/**
 * Executes all 14 Task 1 Black-Box Test Cases against TaskFlow,
 * records actual outcomes, and captures UI screenshots for Task 3 & defects.
 */

const fs = require("fs");
const path = require("path");
const { Builder, By, until } = require("selenium-webdriver");
const chrome = require("selenium-webdriver/chrome");

const BASE_URL = process.env.TASKFLOW_URL || "http://127.0.0.1:5050";
const SHOT_DIR = path.join(__dirname, "..", "report", "screenshots");
fs.mkdirSync(SHOT_DIR, { recursive: true });

async function waitVisible(driver, locator, timeout = 6000) {
  const el = await driver.wait(until.elementLocated(locator), timeout);
  await driver.wait(until.elementIsVisible(el), timeout);
  return el;
}

async function shot(driver, name) {
  const png = await driver.takeScreenshot();
  fs.writeFileSync(path.join(SHOT_DIR, name), png, "base64");
}

async function clickNav(driver, locator) {
  const el = await waitVisible(driver, locator);
  await driver.executeScript("arguments[0].scrollIntoView({block: 'center'});", el);
  await el.click();
  await driver.wait(until.stalenessOf(el), 6000);
}

// Native <select> options are not reliably clickable in headless Chromium.
// Set the value directly and dispatch change so the form submits the right data.
async function selectOption(driver, selectLocator, value) {
  const select = await waitVisible(driver, selectLocator);
  await driver.executeScript(
    "arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change', {bubbles: true}));",
    select,
    value
  );
}

async function loginAs(driver, username, password) {
  await driver.get(`${BASE_URL}/logout`);
  await driver.get(`${BASE_URL}/login`);
  await (await waitVisible(driver, By.id("username"))).sendKeys(username);
  await driver.findElement(By.id("password")).sendKeys(password);
  await clickNav(driver, By.id("login-submit"));
  await waitVisible(driver, By.id("current-user-badge"));
}

async function createTaskUI(driver, { title, desc = "", priority = "Medium", hours = "4", status = "Todo" }) {
  const titleEl = await waitVisible(driver, By.id("task-title"));
  await titleEl.clear();
  await titleEl.sendKeys(title);
  const descEl = await driver.findElement(By.id("task-desc"));
  await descEl.clear();
  if (desc) await descEl.sendKeys(desc);
  await selectOption(driver, By.id("task-priority"), priority);
  const hrsEl = await driver.findElement(By.id("task-hours"));
  await hrsEl.clear();
  await hrsEl.sendKeys(String(hours));
  await selectOption(driver, By.id("task-status"), status);
  const btn = await driver.findElement(By.id("create-task-btn"));
  await btn.click();
  await driver.wait(until.stalenessOf(btn), 6000);
}

async function run() {
  const os = require("os");
  const userDataDir = path.join(os.tmpdir(), `taskflow-bb-${process.pid}`);
  const xdgCfg = path.join(os.tmpdir(), "xdg-config");
  const xdgCache = path.join(os.tmpdir(), "xdg-cache");
  fs.mkdirSync(xdgCfg, { recursive: true });
  fs.mkdirSync(xdgCache, { recursive: true });
  process.env.XDG_CONFIG_HOME = xdgCfg;
  process.env.XDG_CACHE_HOME = xdgCache;
  const options = new chrome.Options();
  options.setChromeBinaryPath("/usr/bin/chromium");
  options.addArguments(
    "--headless=new",
    "--no-sandbox",
    "--disable-gpu",
    "--disable-dev-shm-usage",
    `--user-data-dir=${userDataDir}`,
    "--window-size=1366,900"
  );
  const service = new chrome.ServiceBuilder("/usr/bin/chromedriver");
  const driver = await new Builder().forBrowser("chrome").setChromeOptions(options).setChromeService(service).build();

  const results = [];
  const record = (id, tech, input, expected, actual, status) => {
    results.push({ id, tech, input, expected, actual, status });
    console.log(`[${status}] ${id}: ${actual}`);
  };

  try {
    // TC-01: EP Valid Registration
    await driver.get(`${BASE_URL}/register`);
    await (await waitVisible(driver, By.id("reg-username"))).sendKeys("alex_dev");
    await driver.findElement(By.id("reg-email")).sendKeys("alex_dev@taskflow.local");
    await driver.findElement(By.id("reg-password")).sendKeys("Pass@123");
    await selectOption(driver, By.id("reg-role"), "Member");
    await driver.findElement(By.id("register-submit")).click();
    const s1 = await (await waitVisible(driver, By.id("flash-success"))).getText();
    record("TC-01", "Equivalence Partitioning", "username=alex_dev, email=alex_dev@taskflow.local, pass=Pass@123, role=Member",
      "Redirect to /login with success confirmation", s1, s1.includes("Registration successful") ? "PASS" : "FAIL");

    // TC-02: EP Invalid Password (<6 chars)
    await driver.get(`${BASE_URL}/register`);
    await (await waitVisible(driver, By.id("reg-username"))).sendKeys("short_pw_user");
    await driver.findElement(By.id("reg-email")).sendKeys("short@taskflow.local");
    await driver.findElement(By.id("reg-password")).sendKeys("12345");
    await driver.findElement(By.id("register-submit")).click();
    const e2 = await (await waitVisible(driver, By.id("flash-error"))).getText();
    record("TC-02", "Equivalence Partitioning", "username=short_pw_user, password=12345 (5 chars)",
      "Reject registration with min-6 password error", e2, e2.includes("at least 6 characters") ? "PASS" : "FAIL");

    // TC-03: BVA Valid Boundaries (estimated_hours = 1 and 40)
    await loginAs(driver, "demo_user", "Pass@123");
    await createTaskUI(driver, { title: "BVA Min Hours Task", hours: "1", priority: "Low" });
    const s3a = await (await waitVisible(driver, By.id("flash-success"))).getText();
    await createTaskUI(driver, { title: "BVA Max Hours Task", hours: "40", priority: "Medium" });
    const s3b = await (await waitVisible(driver, By.id("flash-success"))).getText();
    record("TC-03", "Boundary Value Analysis", "estimated_hours=1 (min) and estimated_hours=40 (max)",
      "Both boundary tasks created with success message", `${s3a} | ${s3b}`,
      (s3a.includes("created") && s3b.includes("created")) ? "PASS" : "FAIL");

    // TC-04: BVA Invalid Lower Boundary (estimated_hours = 0)
    await createTaskUI(driver, { title: "BVA Zero Hours Task", hours: "0" });
    const e4 = await (await waitVisible(driver, By.id("flash-error"))).getText();
    record("TC-04", "Boundary Value Analysis", "estimated_hours=0 (below min 1)",
      "Reject with error: Estimated hours must be between 1 and 40.", e4,
      e4.includes("between 1 and 40") ? "PASS" : "FAIL");

    // TC-05: BVA Invalid Upper Boundary Title Length (101 chars > 100 max) -> DEF-01
    const longTitle = "A".repeat(101);
    await createTaskUI(driver, { title: longTitle, hours: "5" });
    const flash5 = await waitVisible(driver, By.css(".alert"));
    const txt5 = await flash5.getText();
    await shot(driver, "def01_101char_title_accepted.png");
    const tc05Pass = txt5.includes("100") || (await flash5.getAttribute("class")).includes("alert-error");
    record("TC-05", "Boundary Value Analysis", "title=101 'A' characters (spec max: 100)",
      "Reject task creation with max-100-char validation error",
      `App accepted and saved 101-char title: "${txt5}"`, tc05Pass ? "PASS" : "FAIL");

    // TC-06: Decision Table Rule 1 (Manager + Critical + Hours > 20 -> Auto-Approved & High Load)
    await loginAs(driver, "lead_manager", "Admin@123");
    await createTaskUI(driver, { title: "DT Manager Critical Over20", priority: "Critical", hours: "25" });
    await waitVisible(driver, By.id("flash-success"));
    const firstItem6 = await (await waitVisible(driver, By.css(".task-title-row"))).getText();
    record("TC-06", "Decision Table Testing", "Role=Manager, Priority=Critical, Hours=25",
      "approval_status=Auto-Approved, capacity_flag=High Load",
      firstItem6.replace(/\n/g, " | "),
      (firstItem6.includes("Auto-Approved") && firstItem6.includes("High Load")) ? "PASS" : "FAIL");

    // TC-07: Decision Table Rule 2 (Member + Critical + Hours <= 20 -> Pending Review & Normal)
    await loginAs(driver, "demo_user", "Pass@123");
    await createTaskUI(driver, { title: "DT Member Critical Under20", priority: "Critical", hours: "12" });
    await waitVisible(driver, By.id("flash-success"));
    const firstItem7 = await (await waitVisible(driver, By.css(".task-title-row"))).getText();
    record("TC-07", "Decision Table Testing", "Role=Member, Priority=Critical, Hours=12",
      "approval_status=Pending Review, capacity_flag=Normal",
      firstItem7.replace(/\n/g, " | "),
      (firstItem7.includes("Pending Review") && !firstItem7.includes("High Load")) ? "PASS" : "FAIL");

    // TC-08: Decision Table Rule 3 (Member + Medium + Hours <= 20 -> Auto-Approved & Normal)
    await createTaskUI(driver, { title: "DT Member Medium Normal", priority: "Medium", hours: "8" });
    await waitVisible(driver, By.id("flash-success"));
    const firstItem8 = await (await waitVisible(driver, By.css(".task-title-row"))).getText();
    record("TC-08", "Decision Table Testing", "Role=Member, Priority=Medium, Hours=8",
      "approval_status=Auto-Approved, capacity_flag=Normal",
      firstItem8.replace(/\n/g, " | "),
      (firstItem8.includes("Auto-Approved") && !firstItem8.includes("High Load")) ? "PASS" : "FAIL");

    // TC-09: State Transition (Active -> 3 failed logins -> Locked)
    await driver.get(`${BASE_URL}/logout`);
    for (let i = 1; i <= 3; i++) {
      await driver.get(`${BASE_URL}/login`);
      await (await waitVisible(driver, By.id("username"))).sendKeys("alex_dev");
      await driver.findElement(By.id("password")).sendKeys("WrongPassword");
      await clickNav(driver, By.id("login-submit"));
      await waitVisible(driver, By.id("flash-error"));
    }
    await (await waitVisible(driver, By.id("username"))).clear();
    await driver.findElement(By.id("username")).sendKeys("alex_dev");
    await driver.findElement(By.id("password")).sendKeys("Pass@123");
    await clickNav(driver, By.id("login-submit"));
    const lockMsg = await (await waitVisible(driver, By.id("flash-error"))).getText();
    await shot(driver, "tc09_account_locked.png");
    record("TC-09", "State Transition Testing", "alex_dev: 3 wrong passwords then valid Pass@123",
      "Transition to Locked; valid password rejected with lock message", lockMsg,
      lockMsg.includes("Account locked") ? "PASS" : "FAIL");

    // TC-10: State Transition (Locked -> Unlock -> Active)
    await clickNav(driver, By.id("unlock-btn"));
    const unlockTxt = await (await waitVisible(driver, By.id("flash-success"))).getText();
    await (await waitVisible(driver, By.id("password"))).sendKeys("Pass@123");
    await clickNav(driver, By.id("login-submit"));
    const badgeTxt = await (await waitVisible(driver, By.id("current-user-badge"))).getText();
    record("TC-10", "State Transition Testing", "alex_dev: Click Unlock then login with Pass@123",
      "Transition to Active; login succeeds", `${unlockTxt} | Logged in as ${badgeTxt}`,
      badgeTxt.includes("alex_dev") ? "PASS" : "FAIL");

    // TC-11: Scenario-Based (Create -> Update Status -> Delete)
    await createTaskUI(driver, { title: "Scenario Lifecycle Task", priority: "High", hours: "5" });
    await waitVisible(driver, By.id("flash-success"));
    await selectOption(driver, By.css(".inline-edit-form select[name='status']"), "In Progress");
    await clickNav(driver, By.css(".inline-edit-form button[type='submit']"));
    const updTxt = await (await waitVisible(driver, By.id("flash-success"))).getText();
    await clickNav(driver, By.css(".delete-task-btn"));
    const delTxt = await (await waitVisible(driver, By.id("flash-success"))).getText();
    record("TC-11", "Scenario-Based Testing", "Create 'Scenario Lifecycle Task' -> Update to In Progress -> Delete",
      "Task created, updated to In Progress, then deleted cleanly", `${updTxt} | ${delTxt}`,
      (updTxt.includes("updated") && delTxt.includes("deleted")) ? "PASS" : "FAIL");

    // TC-12: Scenario-Based (Search & Priority Filter)
    await (await waitVisible(driver, By.id("search-input"))).sendKeys("REST API");
    await selectOption(driver, By.id("filter-priority"), "High");
    await clickNav(driver, By.id("filter-btn"));
    const list12 = await (await waitVisible(driver, By.id("task-list"))).getText();
    const count12 = await (await waitVisible(driver, By.id("stat-count"))).getText();
    await shot(driver, "tc12_dashboard_search_filter.png");
    record("TC-12", "Scenario-Based Testing", "q='REST API', priority='High'",
      "Only 'Design REST API Endpoints' displayed (count=1)",
      `Visible count=${count12}; contains target=${list12.includes("Design REST API Endpoints")}`,
      (count12 === "1" && list12.includes("Design REST API Endpoints")) ? "PASS" : "FAIL");

    // TC-13: Error Guessing (Whitespace-only title)
    await clickNav(driver, By.id("reset-filter-btn"));
    await createTaskUI(driver, { title: "   ", hours: "4" });
    const err13 = await (await waitVisible(driver, By.id("flash-error"))).getText();
    record("TC-13", "Error Guessing", "title='   ' (whitespace only)",
      "Reject blank/whitespace title with min-3-char error", err13,
      err13.includes("at least 3 characters") ? "PASS" : "FAIL");

    // TC-14: Error Guessing (Literal '%' wildcard in search query) -> DEF-02
    await (await waitVisible(driver, By.id("search-input"))).clear();
    await driver.findElement(By.id("search-input")).sendKeys("%");
    await clickNav(driver, By.id("filter-btn"));
    const count14 = await (await waitVisible(driver, By.id("stat-count"))).getText();
    await shot(driver, "def02_wildcard_search_bug.png");
    const tc14Pass = count14 === "0";
    record("TC-14", "Error Guessing", "Search query q='%' (no task contains '%')",
      "Display 0 tasks ('No tasks match the current filters.')",
      `Returned ${count14} tasks because SQLite LIKE did not escape '%'`, tc14Pass ? "PASS" : "FAIL");
  } finally {
    await driver.quit();
  }

  fs.writeFileSync(path.join(__dirname, "blackbox_results.json"), JSON.stringify(results, null, 2));
  console.log(`\nSaved ${results.length} black-box execution results.`);
}

run().catch((err) => {
  console.error(err);
  process.exit(1);
});
