"""
===================================================================
Automated Selenium WebDriver Test Suite (10 Test Cases)
Project: SP23-BSE-131 | EduCore 3-Tier Student Management System
Target: Docker Compose (http://localhost:8080) or Kubernetes (http://localhost:30080)
===================================================================
"""

import os
import sys
import time
import logging
from datetime import datetime

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions

from test_data import TEST_DATA

BASE_URL = os.environ.get('APP_URL', 'http://localhost:8080').rstrip('/')
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_results.log')

# Logger Configuration (Console + Dedicated Log File)
logger = logging.getLogger("SeleniumTestSuite")
logger.setLevel(logging.INFO)
logger.handlers.clear()

file_formatter = logging.Formatter('[%(asctime)s] [%(levelname)s] %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
file_handler = logging.FileHandler(LOG_FILE, mode='w', encoding='utf-8')
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)

console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(logging.Formatter('%(message)s'))
logger.addHandler(console_handler)


def get_driver():
    headless = os.environ.get('HEADLESS', 'true').lower() == 'true'

    try:
        chrome_options = ChromeOptions()
        if headless:
            chrome_options.add_argument('--headless=new')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--window-size=1920,1080')
        return webdriver.Chrome(options=chrome_options)
    except Exception:
        try:
            edge_options = EdgeOptions()
            if headless:
                edge_options.add_argument('--headless=new')
            edge_options.add_argument('--no-sandbox')
            edge_options.add_argument('--disable-dev-shm-usage')
            edge_options.add_argument('--window-size=1920,1080')
            return webdriver.Edge(options=edge_options)
        except Exception as e:
            logger.error(f"Could not initialize browser driver: {e}")
            sys.exit(1)


class TestRunner:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 12)
        self.results = []
        self.start_time = time.time()
        self.dynamic_user = None
        self.search_target_reg = "SP23-BSE-131"

    def record_result(self, tc_id, title, status, details=""):
        self.results.append({"id": tc_id, "title": title, "status": status, "details": details})
        if status == "PASS":
            logger.info(f"  [PASS] {tc_id}: {title} — {details}")
        else:
            logger.error(f"  [FAIL] {tc_id}: {title} | Error: {details}")

    # TC-01: Homepage loads & 3-tier status banner verifies API connectivity
    def test_01_home_page_branding(self):
        tc_id = "TC-01"
        title = "Homepage Load, Branding & 3-Tier Status Check"
        logger.info(f"\n--- Running {tc_id}: {title} ---")
        try:
            self.driver.get(BASE_URL)
            assert TEST_DATA["tc01_home"]["expected_title"] in self.driver.title

            brand_el = self.wait.until(EC.presence_of_element_located((By.ID, TEST_DATA["tc01_home"]["brand_id"])))
            assert TEST_DATA["tc01_home"]["expected_badge"] in brand_el.text

            # Wait for frontend JS to fetch backend /api/health
            self.wait.until(lambda d: "Healthy" in d.find_element(By.ID, "pill-backend").text)
            db_pill = self.driver.find_element(By.ID, "pill-database").text
            assert "Healthy" in db_pill, f"Expected healthy DB pill, got: {db_pill}"

            self.record_result(tc_id, title, "PASS", "Homepage loaded; Frontend -> Backend -> Database healthy.")
        except Exception as e:
            self.record_result(tc_id, title, "FAIL", str(e))

    # TC-02: Student user registration workflow via REST API
    def test_02_valid_registration(self):
        tc_id = "TC-02"
        title = "Student User Registration Workflow (Happy Path)"
        logger.info(f"\n--- Running {tc_id}: {title} ---")
        try:
            ts = int(time.time())
            data = TEST_DATA["tc02_valid_registration"]
            username = f"aut_{ts}"
            reg_num = f"SP23-AUT-{ts % 1000:03d}"
            email = f"aut_{ts}@university.edu.pk"
            self.dynamic_user = {"username": username, "reg_num": reg_num, "email": email, "password": data["password"]}

            self.driver.get(f"{BASE_URL}/register.html")
            self.wait.until(EC.presence_of_element_located((By.ID, "full_name"))).send_keys(data["full_name"])
            self.driver.find_element(By.ID, "reg_number").send_keys(reg_num)
            self.driver.find_element(By.ID, "username").send_keys(username)
            self.driver.find_element(By.ID, "email").send_keys(email)
            self.driver.find_element(By.ID, "password").send_keys(data["password"])
            self.driver.find_element(By.ID, "confirm_password").send_keys(data["confirm_password"])
            self.driver.find_element(By.ID, "register-submit-btn").click()

            self.wait.until(EC.presence_of_element_located((By.ID, "login-submit-btn")))
            self.record_result(tc_id, title, "PASS", f"Registered '{username}' and redirected to login.")
        except Exception as e:
            self.record_result(tc_id, title, "FAIL", str(e))

    # TC-03: Duplicate registration prevention
    def test_03_duplicate_registration_validation(self):
        tc_id = "TC-03"
        title = "Duplicate Registration Prevention Validation"
        logger.info(f"\n--- Running {tc_id}: {title} ---")
        try:
            if not self.dynamic_user:
                raise RuntimeError("Dynamic user from TC-02 missing.")

            self.driver.get(f"{BASE_URL}/register.html")
            self.wait.until(EC.presence_of_element_located((By.ID, "full_name"))).send_keys("Duplicate Student")
            self.driver.find_element(By.ID, "reg_number").send_keys(self.dynamic_user["reg_num"])
            self.driver.find_element(By.ID, "username").send_keys(self.dynamic_user["username"])
            self.driver.find_element(By.ID, "email").send_keys(self.dynamic_user["email"])
            self.driver.find_element(By.ID, "password").send_keys("Password123!")
            self.driver.find_element(By.ID, "confirm_password").send_keys("Password123!")
            self.driver.find_element(By.ID, "register-submit-btn").click()

            # Wait for the alert TEXT, not just the element: the alert box
            # already exists in the page (hidden/empty), so presence alone
            # returns instantly before the backend reply fills it in.
            self.wait.until(
                lambda d: any(
                    "already taken" in el.text or "already registered" in el.text
                    for el in d.find_elements(By.CLASS_NAME, "alert")
                )
            )
            self.record_result(tc_id, title, "PASS", "Backend returned conflict warning for duplicate user.")
        except Exception as e:
            self.record_result(tc_id, title, "FAIL", str(e))

    # TC-04: Password mismatch client-side validation
    def test_04_password_mismatch(self):
        tc_id = "TC-04"
        title = "Registration Password Confirmation Mismatch Validation"
        logger.info(f"\n--- Running {tc_id}: {title} ---")
        try:
            data = TEST_DATA["tc04_password_mismatch"]
            ts = int(time.time())
            self.driver.get(f"{BASE_URL}/register.html")
            self.wait.until(EC.presence_of_element_located((By.ID, "full_name"))).send_keys(data["full_name"])
            self.driver.find_element(By.ID, "reg_number").send_keys(data["reg_number"])
            self.driver.find_element(By.ID, "username").send_keys(f"mis_{ts}")
            self.driver.find_element(By.ID, "email").send_keys(f"mis_{ts}@university.edu.pk")
            self.driver.find_element(By.ID, "password").send_keys(data["password"])
            self.driver.find_element(By.ID, "confirm_password").send_keys(data["confirm_password"])
            self.driver.find_element(By.ID, "register-submit-btn").click()

            # Wait for the alert TEXT, not just the element: the alert box
            # already exists in the page (hidden/empty), so presence alone
            # returns instantly before the validation message is filled in.
            self.wait.until(
                lambda d: any(
                    "Passwords do not match" in el.text
                    for el in d.find_elements(By.CLASS_NAME, "alert-danger")
                )
            )
            self.record_result(tc_id, title, "PASS", "Mismatch alert rendered properly.")
        except Exception as e:
            self.record_result(tc_id, title, "FAIL", str(e))

    # TC-05: Invalid login rejected with 401
    def test_05_invalid_login(self):
        tc_id = "TC-05"
        title = "Authentication Security - Invalid Credentials Rejection"
        logger.info(f"\n--- Running {tc_id}: {title} ---")
        try:
            data = TEST_DATA["tc05_invalid_login"]
            self.driver.get(f"{BASE_URL}/login.html")
            self.wait.until(EC.presence_of_element_located((By.ID, "username_or_email"))).send_keys(data["username"])
            self.driver.find_element(By.ID, "password").send_keys(data["password"])
            self.driver.find_element(By.ID, "login-submit-btn").click()

            # Wait for the alert TEXT, not just the element: the alert box
            # already exists in the page (hidden/empty), so presence alone
            # returns instantly before the error message is filled in.
            self.wait.until(
                lambda d: any(
                    "Invalid credentials" in el.text
                    for el in d.find_elements(By.CLASS_NAME, "alert-danger")
                )
            )
            self.record_result(tc_id, title, "PASS", "Invalid credentials rejected cleanly.")
        except Exception as e:
            self.record_result(tc_id, title, "FAIL", str(e))

    # TC-06: Valid admin login & token session
    def test_06_valid_login(self):
        tc_id = "TC-06"
        title = "Valid User Login & Protected Dashboard Redirect"
        logger.info(f"\n--- Running {tc_id}: {title} ---")
        try:
            data = TEST_DATA["tc06_valid_login"]
            self.driver.get(f"{BASE_URL}/login.html")
            self.wait.until(EC.presence_of_element_located((By.ID, "username_or_email"))).send_keys(data["username"])
            self.driver.find_element(By.ID, "password").send_keys(data["password"])
            self.driver.find_element(By.ID, "login-submit-btn").click()

            self.wait.until(lambda d: data["expected_welcome_name"] in d.find_element(By.ID, "dashboard-welcome").text)
            assert self.driver.find_element(By.ID, "nav-students").is_displayed()
            assert self.driver.find_element(By.ID, "nav-courses").is_displayed()
            assert self.driver.find_element(By.ID, "btn-logout").is_displayed()
            self.record_result(tc_id, title, "PASS", f"Signed in as '{data['expected_welcome_name']}'.")
        except Exception as e:
            self.record_result(tc_id, title, "FAIL", str(e))

    # TC-07: Academic dashboard KPIs & Honor Roll populated from API
    def test_07_dashboard_kpis(self):
        tc_id = "TC-07"
        title = "Academic Dashboard KPIs & Honor Roll API Verification"
        logger.info(f"\n--- Running {tc_id}: {title} ---")
        try:
            self.driver.get(f"{BASE_URL}/dashboard.html")
            for kpi_id in TEST_DATA["tc07_dashboard_kpis"]["kpi_ids"]:
                self.wait.until(lambda d, kid=kpi_id: d.find_element(By.ID, kid).text.strip() not in ("", "--"))
                val = self.driver.find_element(By.ID, kpi_id).text.strip()
                assert val.replace('.', '', 1).isdigit(), f"Invalid KPI '{val}' for {kpi_id}"

            table = self.driver.find_element(By.CLASS_NAME, "academic-table")
            assert table.is_displayed()
            self.record_result(tc_id, title, "PASS", "All 4 KPI cards & Honor Roll populated via REST API.")
        except Exception as e:
            self.record_result(tc_id, title, "FAIL", str(e))

    # TC-08: Enroll new student record via modal (Frontend -> Backend -> PostgreSQL)
    def test_08_enroll_student_modal(self):
        tc_id = "TC-08"
        title = "Student Directory - Modal Enrollment (End-to-End DB Write)"
        logger.info(f"\n--- Running {tc_id}: {title} ---")
        try:
            data = TEST_DATA["tc08_enroll_student"]
            ts = int(time.time())
            dynamic_reg = f"SP23-E2E-{ts % 1000:03d}"
            dynamic_name = f"Zayd Malik {ts % 100}"
            self.search_target_reg = dynamic_reg

            self.driver.get(f"{BASE_URL}/students.html")
            open_btn = self.wait.until(EC.element_to_be_clickable((By.ID, "openAddStudentModalBtn")))
            open_btn.click()

            self.wait.until(EC.visibility_of_element_located((By.ID, "inputStudentName"))).send_keys(dynamic_name)
            self.driver.find_element(By.ID, "inputStudentReg").send_keys(dynamic_reg)
            self.driver.find_element(By.ID, "inputStudentEmail").send_keys(f"{dynamic_reg.lower()}@university.edu.pk")
            Select(self.driver.find_element(By.ID, "inputStudentDept")).select_by_visible_text(data["department"])
            self.driver.find_element(By.ID, "btnSubmitStudent").click()

            self.wait.until(EC.text_to_be_present_in_element((By.ID, "studentsGrid"), dynamic_reg))
            self.record_result(tc_id, title, "PASS", f"Enrolled '{dynamic_name}' ({dynamic_reg}) and verified in DOM.")
        except Exception as e:
            self.record_result(tc_id, title, "FAIL", str(e))

    # TC-09: Directory instant live search & clear
    def test_09_directory_search_filter(self):
        tc_id = "TC-09"
        title = "Student Directory Live Search & Filter Behavior"
        logger.info(f"\n--- Running {tc_id}: {title} ---")
        try:
            self.driver.get(f"{BASE_URL}/students.html")
            self.wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "student-card")))
            query = self.search_target_reg

            search_box = self.driver.find_element(By.ID, "studentSearchInput")
            search_box.clear()
            search_box.send_keys(query)
            self.driver.execute_script("arguments[0].dispatchEvent(new Event('input', { bubbles: true }));", search_box)
            time.sleep(0.4)

            visible = [c for c in self.driver.find_elements(By.CLASS_NAME, "student-card") if c.is_displayed()]
            assert len(visible) == 1 and query in visible[0].text, f"Expected 1 card for {query}, got {len(visible)}"

            self.driver.execute_script("arguments[0].value=''; arguments[0].dispatchEvent(new Event('input', { bubbles: true }));", search_box)
            time.sleep(0.4)
            restored = [c for c in self.driver.find_elements(By.CLASS_NAME, "student-card") if c.is_displayed()]
            assert len(restored) > len(visible)
            self.record_result(tc_id, title, "PASS", f"Search filtered ({len(visible)}) and restored ({len(restored)}) cards.")
        except Exception as e:
            self.record_result(tc_id, title, "FAIL", str(e))

    # TC-10: Navigation to Course Catalog & /api/health verification
    def test_10_course_catalog_and_health(self):
        tc_id = "TC-10"
        title = "Course Catalog Navigation & /api/health API Response"
        logger.info(f"\n--- Running {tc_id}: {title} ---")
        try:
            self.driver.get(f"{BASE_URL}/dashboard.html")
            nav_courses = self.wait.until(EC.element_to_be_clickable((By.ID, "nav-courses")))
            nav_courses.click()

            self.wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "course-card")))
            assert TEST_DATA["tc10_course_and_health"]["expected_course_code"] in self.driver.page_source

            self.driver.get(f"{BASE_URL}{TEST_DATA['tc10_course_and_health']['health_endpoint']}")
            page_text = self.driver.page_source
            assert '"status": "healthy"' in page_text or '"status":"healthy"' in page_text
            assert '"database": "healthy"' in page_text or '"database":"healthy"' in page_text
            self.record_result(tc_id, title, "PASS", "Course catalog loaded & /api/health returned healthy JSON.")
        except Exception as e:
            self.record_result(tc_id, title, "FAIL", str(e))

    def run_all(self):
        logger.info("=" * 72)
        logger.info("   SELENIUM AUTOMATED TEST SUITE — EDUCORE 3-TIER SMS (SP23-BSE-131)")
        logger.info(f"   Target URL : {BASE_URL}")
        logger.info(f"   Log File   : {LOG_FILE}")
        logger.info(f"   Started At : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 72)

        for test in [
            self.test_01_home_page_branding,
            self.test_02_valid_registration,
            self.test_03_duplicate_registration_validation,
            self.test_04_password_mismatch,
            self.test_05_invalid_login,
            self.test_06_valid_login,
            self.test_07_dashboard_kpis,
            self.test_08_enroll_student_modal,
            self.test_09_directory_search_filter,
            self.test_10_course_catalog_and_health,
        ]:
            test()

        total = len(self.results)
        passed = sum(1 for r in self.results if r["status"] == "PASS")
        failed = total - passed
        duration = round(time.time() - self.start_time, 2)
        pass_rate = round((passed / total) * 100, 1)

        lines = [
            "\n" + "=" * 72,
            "                    TEST EXECUTION SUMMARY REPORT",
            "=" * 72,
            f"{'Test ID':<8} | {'Status':<6} | {'Test Case Description':<52}",
            "-" * 72,
        ]
        for r in self.results:
            tag = "[PASS]" if r["status"] == "PASS" else "[FAIL]"
            lines.append(f"{r['id']:<8} | {tag:<6} | {r['title'][:52]:<52}")
        lines.extend([
            "-" * 72,
            f"Total Test Cases : {total}",
            f"Passed           : {passed}",
            f"Failed           : {failed}",
            f"Success Rate     : {pass_rate}%",
            f"Total Duration   : {duration} seconds",
            f"Log Output File  : {LOG_FILE}",
            "=" * 72 + "\n",
        ])
        logger.info("\n".join(lines))
        return passed == total


def main():
    driver = get_driver()
    driver.implicitly_wait(6)
    try:
        runner = TestRunner(driver)
        if not runner.run_all():
            sys.exit(1)
    finally:
        driver.quit()


if __name__ == '__main__':
    main()
