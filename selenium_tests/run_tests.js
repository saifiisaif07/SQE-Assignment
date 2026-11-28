/**
 * Task 4: Selenium WebDriver (JavaScript) Automation Suite
 * Automates 4 test cases from Task 1 (TC-01, TC-02, TC-09, TC-11/12)
 * against the locally running TaskFlow Flask application.
 */

const fs = require("fs");
const path = require("path");
const assert = require("assert");
const { Builder, By, until } = require("selenium-webdriver");
const chrome = require("selenium-webdriver/chrome");

const BASE_URL = process.env.TASKFLOW_URL || "http://127.0.0.1:5050";
// Overridable so the suite also runs where Chrome ships as `google-chrome`.
const CHROME_BINARY = process.env.CHROME_BINARY || "/usr/bin/chromium";
const CHROME_DRIVER = process.env.CHROME_DRIVER || "/usr/bin/chromedriver";
const SCREENSHOT_DIR = path.join(__dirname, "screenshots");
const LOG_FILE = path.join(__dirname, "selenium_execution.log");

fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });
const logs = [];

function log(msg) {
  const line = `[${new Date().toISOString()}] ${msg}`;
  console.log(line);
  logs.push(line);
}

async function saveScreenshot(driver, filename) {
  const png = await driver.takeScreenshot();
  const outPath = path.join(SCREENSHOT_DIR, filename);
  fs.writeFileSync(outPath, png, "base64");
  log(`Saved screenshot: ${outPath}`);
}

async function waitVisible(driver, locator, timeout = 6000) {
  const el = await driver.wait(until.elementLocated(locator), timeout);
  await driver.wait(until.elementIsVisible(el), timeout);
  return el;
}

// Native <select> options are not reliably clickable in headless Chromium.
async function clickNav(driver, locator) {
  const el = await waitVisible(driver, locator);
  await el.click();
  await driver.wait(until.stalenessOf(el), 6000);
}

async function selectOption(driver, selectLocator, value) {
  const select = await waitVisible(driver, selectLocator);
  await driver.executeScript(
    "arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change', {bubbles: true}));",
    select,
    value
  );
}

async function runSuite() {
  const os = require("os");
  const userDataDir = path.join(os.tmpdir(), `taskflow-sel-${process.pid}`);
  const xdgCfg = path.join(os.tmpdir(), "xdg-config");
  const xdgCache = path.join(os.tmpdir(), "xdg-cache");
  fs.mkdirSync(xdgCfg, { recursive: true });
  fs.mkdirSync(xdgCache, { recursive: true });
  process.env.XDG_CONFIG_HOME = xdgCfg;
  process.env.XDG_CACHE_HOME = xdgCache;
  const options = new chrome.Options();
  options.setChromeBinaryPath(CHROME_BINARY);
  options.addArguments(
    "--headless=new",
    "--no-sandbox",
    "--disable-gpu",
    "--disable-dev-shm-usage",
    `--user-data-dir=${userDataDir}`,
    "--window-size=1366,900"
  );

  const service = new chrome.ServiceBuilder(CHROME_DRIVER);
  const driver = await new Builder()
    .forBrowser("chrome")
    .setChromeOptions(options)
    .setChromeService(service)
    .build();

  const results = [];
  const uniqueTag = Date.now().toString().slice(-5);
  const testUser = `sel_user_${uniqueTag}`;

  try {
    // ------------------------------------------------------------------
    // Test 1 (TC-01): Positive - User Registration & Sign In
    // ------------------------------------------------------------------
    log("Starting Selenium Test 1 (TC-01): Valid Registration & Login");
    await driver.get(`${BASE_URL}/register`);
    await (await waitVisible(driver, By.id("reg-username"))).sendKeys(testUser);
    await driver.findElement(By.id("reg-email")).sendKeys(`${testUser}@example.com`);
    await driver.findElement(By.id("reg-password")).sendKeys("Pass@123");
    await clickNav(driver, By.id("register-submit"));

    const regSuccess = await waitVisible(driver, By.id("flash-success"));
    const regMsg = await regSuccess.getText();
    assert(regMsg.includes("Registration successful"), `Unexpected message: ${regMsg}`);

    await (await waitVisible(driver, By.id("username"))).sendKeys(testUser);
    await driver.findElement(By.id("password")).sendKeys("Pass@123");
    await clickNav(driver, By.id("login-submit"));

    const badge = await waitVisible(driver, By.id("current-user-badge"));
    assert((await badge.getText()).includes(testUser), "Dashboard badge missing user");
    await saveScreenshot(driver, "01_tc01_login_dashboard.png");
    results.push({ id: "TC-01", name: "Valid Registration & Login", status: "PASS" });
    log("PASS: TC-01 Valid Registration & Login");

    await clickNav(driver, By.id("logout-btn"));
    await waitVisible(driver, By.id("login-form"));

    // ------------------------------------------------------------------
    // Test 2 (TC-02): Negative - Registration with Short Password (< 6 chars)
    // ------------------------------------------------------------------
    log("Starting Selenium Test 2 (TC-02): Invalid Short Password Registration");
    await driver.get(`${BASE_URL}/register`);
    await (await waitVisible(driver, By.id("reg-username"))).sendKeys(`bad_${uniqueTag}`);
    await driver.findElement(By.id("reg-email")).sendKeys(`bad_${uniqueTag}@example.com`);
    await driver.findElement(By.id("reg-password")).sendKeys("12345");
    await clickNav(driver, By.id("register-submit"));

    const errBanner = await waitVisible(driver, By.id("flash-error"));
    const errText = await errBanner.getText();
    assert(errText.includes("at least 6 characters"), `Unexpected error: ${errText}`);
    await saveScreenshot(driver, "02_tc02_short_password_error.png");
    results.push({ id: "TC-02", name: "Negative Short Password Validation", status: "PASS" });
    log("PASS: TC-02 Negative Short Password Validation");

    // ------------------------------------------------------------------
    // Test 3 (TC-09 & TC-10): Negative / State Transition - Account Lockout & Unlock
    // ------------------------------------------------------------------
    log("Starting Selenium Test 3 (TC-09/10): 3 Failed Logins Lockout & Unlock");
    for (let attempt = 1; attempt <= 3; attempt++) {
      await driver.get(`${BASE_URL}/login`);
      const uField = await waitVisible(driver, By.id("username"));
      await uField.clear();
      await uField.sendKeys(testUser);
      await driver.findElement(By.id("password")).sendKeys("WrongPass!");
      await clickNav(driver, By.id("login-submit"));
      await waitVisible(driver, By.id("flash-error"));
    }

    // Verify valid password is now rejected because state is Locked
    await (await waitVisible(driver, By.id("username"))).clear();
    await driver.findElement(By.id("username")).sendKeys(testUser);
    await driver.findElement(By.id("password")).sendKeys("Pass@123");
    await clickNav(driver, By.id("login-submit"));

    const lockErr = await (await waitVisible(driver, By.id("flash-error"))).getText();
    assert(lockErr.includes("Account locked"), `Expected lockout message, got: ${lockErr}`);
    await saveScreenshot(driver, "03_tc09_account_locked.png");

    // Unlock account and verify login succeeds
    await clickNav(driver, By.id("unlock-btn"));
    const unlockMsg = await (await waitVisible(driver, By.id("flash-success"))).getText();
    assert(unlockMsg.includes("unlocked"), `Expected unlock confirmation, got: ${unlockMsg}`);

    await (await waitVisible(driver, By.id("password"))).sendKeys("Pass@123");
    await clickNav(driver, By.id("login-submit"));
    await waitVisible(driver, By.id("current-user-badge"));
    results.push({ id: "TC-09/10", name: "Account Lockout & Unlock Transition", status: "PASS" });
    log("PASS: TC-09/10 Account Lockout & Unlock Transition");

    // ------------------------------------------------------------------
    // Test 4 (TC-11 & TC-12): Positive - Task Create, Search, Update, Delete
    // ------------------------------------------------------------------
    log("Starting Selenium Test 4 (TC-11/12): Task CRUD & Search Workflow");
    const taskTitle = `Selenium E2E Check ${uniqueTag}`;
    await (await waitVisible(driver, By.id("task-title"))).sendKeys(taskTitle);
    await driver.findElement(By.id("task-desc")).sendKeys("Automated CRUD and search verification");
    await selectOption(driver, By.id("task-priority"), "High");
    const hrs = driver.findElement(By.id("task-hours"));
    await hrs.clear();
    await hrs.sendKeys("6");
    const createBtn = await driver.findElement(By.id("create-task-btn"));
    await createBtn.click();
    await driver.wait(until.stalenessOf(createBtn), 6000);

    await waitVisible(driver, By.id("flash-success"));

    // Search & filter for the newly created task
    await (await waitVisible(driver, By.id("search-input"))).sendKeys(taskTitle);
    await selectOption(driver, By.id("filter-priority"), "High");
    const filterBtn = await driver.findElement(By.id("filter-btn"));
    await filterBtn.click();
    await driver.wait(until.stalenessOf(filterBtn), 6000);

    const taskList = await waitVisible(driver, By.id("task-list"));
    const listText = await taskList.getText();
    assert(listText.includes(taskTitle), "Created task not found after search/filter");
    await saveScreenshot(driver, "04_tc11_task_crud_search.png");

    // Update status to Done
    await selectOption(driver, By.css(".inline-edit-form select[name='status']"), "Done");
    const updBtn = await driver.findElement(By.css(".inline-edit-form button[type='submit']"));
    await updBtn.click();
    await driver.wait(until.stalenessOf(updBtn), 6000);
    const updMsg = await (await waitVisible(driver, By.id("flash-success"))).getText();
    assert(updMsg.includes("updated"), `Expected update message, got: ${updMsg}`);

    // Filter again & delete the test task
    await (await waitVisible(driver, By.id("search-input"))).sendKeys(taskTitle);
    const filterBtn2 = await driver.findElement(By.id("filter-btn"));
    await filterBtn2.click();
    await driver.wait(until.stalenessOf(filterBtn2), 6000);
    const delBtn = await waitVisible(driver, By.css(".delete-task-btn"));
    await delBtn.click();
    await driver.wait(until.stalenessOf(delBtn), 6000);
    const delMsg = await (await waitVisible(driver, By.id("flash-success"))).getText();
    assert(delMsg.includes("deleted"), `Expected delete message, got: ${delMsg}`);

    results.push({ id: "TC-11/12", name: "Task CRUD, Status Update & Search E2E", status: "PASS" });
    log("PASS: TC-11/12 Task CRUD, Status Update & Search E2E");
  } finally {
    await driver.quit();
    fs.writeFileSync(LOG_FILE, logs.join("\n") + "\n");
  }

  console.log("\n=== SELENIUM SUMMARY ===");
  console.table(results);
  const failed = results.filter((r) => r.status !== "PASS");
  if (failed.length > 0) process.exit(1);
}

runSuite().catch((err) => {
  console.error("Selenium suite failed:", err);
  process.exit(1);
});
