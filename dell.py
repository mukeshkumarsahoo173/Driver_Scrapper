import time
import csv
import re
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup


if len(sys.argv) < 3:
    print("Usage: python dell.py <URL> <OUTPUT_CSV>")
    sys.exit(1)

URL = sys.argv[1]
OUTPUT_CSV = sys.argv[2]


options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--window-size=1920,1080")
options.add_argument("--force-device-scale-factor=1")
options.add_argument("--disable-gpu")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--no-sandbox")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--disable-features=VizDisplayCompositor")
options.add_argument("--log-level=3")
options.add_argument(
    "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

try:
    driver.get(URL)
    driver.set_window_size(1920, 1080)

    # Wait for page body
    WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.TAG_NAME, "body")))

    # Accept cookies if present
    try:
        cookie_btn = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.ID, "onetrust-accept-btn-handler"))
        )
        driver.execute_script("arguments[0].click();", cookie_btn)
        print("Accepted cookies")
    except:
        print("No cookie banner found")

    # Click "Select Drivers" using JS
    select_btn = WebDriverWait(driver, 40).until(
        EC.presence_of_element_located((By.ID, "dnd-manual-drivers"))
    )
    driver.execute_script("arguments[0].scrollIntoView(); arguments[0].click();", select_btn)
    print("Clicked Select Drivers via JS")

    # --- Click Categories label via JS ---
    time.sleep(2)
    clicked = driver.execute_script("""
        var label = document.querySelector('label.dds__radio-button__label[for="dnd-radio-button-grpBy-cat"]');
        if(label){ label.scrollIntoView(); label.click(); return true; } else { return false; }
    """)
    if clicked:
        print("Clicked Categories via JS")
    else:
        print("Categories label not found")

    # --- Wait until expandable rows appear ---
    try:
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "button.dds__td--expandable__button"))
        )
        print("Driver table loaded, ready to expand rows")
    except TimeoutException:
        print("No expandable rows found after Categories click")

    # --- Expand all rows ---
    expand_buttons = driver.find_elements(
        By.CSS_SELECTOR, "button.dds__td--expandable__button[aria-expanded='false']"
    )
    print(f"Found {len(expand_buttons)} rows to expand")
    for index, btn in enumerate(expand_buttons, start=1):
        driver.execute_script("arguments[0].scrollIntoView(true);", btn)
        driver.execute_script("arguments[0].click();", btn)
        print(f"Expanded row {index}")
        time.sleep(0.3)

    # --- Scrape File Name and Version ---
    soup = BeautifulSoup(driver.page_source, "html.parser")
    rows = []

    for container in soup.select("div.dds__tr"):
        # File Name
        file_div = container.select_one("div.dds__col-1:has(h6:contains('File Name'))")
        file_name = ""
        if file_div:
            file_text = file_div.find('h6').next_sibling
            if file_text:
                file_name = file_text.strip()

        # Version
        version_div = container.select_one("div.dds__col-1:has(h6:contains('Version'))")
        version_text = ""
        if version_div:
            ver_text = version_div.find('h6').next_sibling
            if ver_text:
                version_text = ver_text.strip()

        if file_name or version_text:
            rows.append([file_name, version_text])

    # ---------- Filter files that contain keywords AND valid extensions ----------
    intel_re = re.compile(r"\bIntel\b", re.IGNORECASE)
    others_re = re.compile(r"\b(Driver|Wi-Fi|audio|graphics|bluetooth)\b", re.IGNORECASE)

    filtered_results = []
    for fname, ver in rows:
        if intel_re.search(fname) and others_re.search(fname):
            filtered_results.append([fname, ver])

    # --- Save filtered results to CSV ---
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["File Name", "Version"])
        writer.writerows(filtered_results)

    print(f"Saved {len(filtered_results)} filtered drivers to {OUTPUT_CSV}")

finally:
    driver.quit()
    print("Finished.")