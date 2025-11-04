import os
import time
import csv
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from webdriver_manager.chrome import ChromeDriverManager

# Load environment variables
load_dotenv()

LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL")
LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD")
OUTPUT_CSV = "output/profiles.csv"

# Add your profile URLs here (20 max for testing)
PROFILE_URLS = [
    "https://www.linkedin.com/in/arun-srinivasan-33b974223/",
    "https://www.linkedin.com/in/arvind-srinivasan07/",
    # add more here...
]

# -------- SETUP DRIVER --------
def start_driver():
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--disable-notifications")
    # Optional headless mode:
    # chrome_options.add_argument("--headless=new")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    return driver


# -------- LOGIN TO LINKEDIN (optional for test account) --------
def login_linkedin(driver):
    if not LINKEDIN_EMAIL or not LINKEDIN_PASSWORD:
        print("⚠️  No credentials found in .env — skipping login.")
        return
    print("🔐 Logging into LinkedIn (test account)...")
    driver.get("https://www.linkedin.com/login")
    try:
        WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.ID, "username")))
        email_field = driver.find_element(By.ID, "username")
        password_field = driver.find_element(By.ID, "password")
        email_field.send_keys(LINKEDIN_EMAIL)
        password_field.send_keys(LINKEDIN_PASSWORD)
        password_field.send_keys(Keys.RETURN)
        time.sleep(5)
        print("✅ Logged in successfully (if credentials are valid).")
    except Exception as e:
        print("❌ Login failed or took too long:", e)


# -------- SAFE TEXT EXTRACTOR --------
def safe_get_text(driver, selectors):
    for sel in selectors:
        try:
            el = driver.find_element(By.CSS_SELECTOR, sel)
            txt = el.text.strip()
            if txt:
                return txt
        except NoSuchElementException:
            continue
    return ""


# -------- SCRAPE PROFILE --------
def scrape_profile(driver, url):
    data = {"profile_url": url}

    # Wait for page to load name section
    try:
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "h1.text-heading-xlarge, div.text-heading-xlarge"))
        )
    except TimeoutException:
        print("⏳ Timeout waiting for profile to load.")

    # Extract fields with improved selectors
    data['name'] = safe_get_text(driver, [
        "h1.inline.t-24.v-align-middle.break-words",
        "h1[class*='break-words']",
        "div.text-heading-xlarge"
    ])
    data["headline"] = safe_get_text(driver, [
        "div.text-body-medium.break-words",
        ".pv-text-details__left-panel div.text-body-medium"
    ])
    data["location"] = safe_get_text(driver, [
        "span.text-body-small.inline.t-black--light.break-words",
        ".pv-text-details__left-panel span.text-body-small"
    ])
    data["about"] = safe_get_text(driver, [
        "section.pv-about-section div.inline-show-more-text",
        "section#about div.inline-show-more-text"
    ])

    # Simple experience parsing
    try:
        exp_elems = driver.find_elements(By.CSS_SELECTOR, "section#experience-section li")
        exps = [e.text.replace("\n", " | ") for e in exp_elems[:5]]
        data["experience"] = " || ".join(exps)
    except Exception:
        data["experience"] = ""

    # Debug prints
    print(f"\n🧾 Scraped data for: {url}")
    print(f"Name: {data['name'] or '❌ Not found'}")
    print(f"Headline: {data['headline'] or '❌ Not found'}")
    print(f"Location: {data['location'] or '❌ Not found'}\n")

    return data


# -------- OPEN PROFILE VIA GOOGLE SEARCH (optional) --------
def open_via_google(driver, url):
    driver.get("https://www.google.com")
    time.sleep(2)
    search = driver.find_element(By.NAME, "q")
    search.send_keys(url)
    search.send_keys(Keys.RETURN)
    time.sleep(3)
    try:
        first = driver.find_element(By.CSS_SELECTOR, "div.yuRUbf a")
        first.click()
        time.sleep(5)
        return True
    except NoSuchElementException:
        print("Google search result not found; opening directly.")
        driver.get(url)
        time.sleep(5)
        return False


# -------- WRITE CSV --------
def append_to_csv(row):
    header = ["profile_url", "name", "headline", "location", "about", "experience"]
    os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
    file_exists = os.path.exists(OUTPUT_CSV)
    with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


# -------- MAIN --------
def main():
    driver = start_driver()
    try:
        login_linkedin(driver)
        for url in PROFILE_URLS:
            print(f"🔎 Processing: {url}")
            open_via_google(driver, url)
            data = scrape_profile(driver, url)
            append_to_csv(data)
            print(f"💾 Saved: {data.get('name', 'No name')} to CSV\n")
            time.sleep(5)
    except Exception as e:
        print("❌ Error:", e)
    finally:
        driver.quit()
        print("\n✅ Scraping completed. Check output/profiles.csv")


if __name__ == "__main__":
    main()
