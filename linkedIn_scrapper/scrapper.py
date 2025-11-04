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
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager

# ------------------ CONFIG ------------------
load_dotenv()

LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL")
LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD")
OUTPUT_DIR = "output"
OUTPUT_CSV = os.path.join(OUTPUT_DIR, "profiles.csv")

# ------------------ SETUP DRIVER ------------------
def start_driver(headless=False):
    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    if headless:
        chrome_options.add_argument("--headless=new")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    return driver


# ------------------ LOGIN ------------------
def login_linkedin(driver):
    print("🔐 Logging into LinkedIn...")
    driver.get("https://www.linkedin.com/login")
    try:
        WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.ID, "username")))
        driver.find_element(By.ID, "username").send_keys(LINKEDIN_EMAIL)
        driver.find_element(By.ID, "password").send_keys(LINKEDIN_PASSWORD)
        driver.find_element(By.ID, "password").send_keys(Keys.RETURN)
        WebDriverWait(driver, 10).until(EC.url_contains("feed"))
        print("✅ Logged in successfully!")
    except Exception as e:
        print(f"❌ Login failed: {e}")


# ------------------ SAFE GET TEXT ------------------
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


# ------------------ SCROLL HELPER ------------------
def scroll_page(driver, pause=1.5):
    """Scrolls the page to trigger lazy loading."""
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(pause)


# ------------------ SCRAPE PROFILE ------------------
def scrape_profile(driver, url):
    data = {"profile_url": url}
    try:
        driver.get(url)
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "h1"))
        )
        time.sleep(2)
        scroll_page(driver, 2)

        # --- Extract main info ---
        data["name"] = safe_get_text(driver, [
            "h1.text-heading-xlarge",
            "h1.inline.t-24.v-align-middle.break-words",
            "h1[class*='break-words']",
        ])
        data["headline"] = safe_get_text(driver, [
            "div.text-body-medium.break-words",
            ".pv-text-details__left-panel div.text-body-medium",
        ])
        data["location"] = safe_get_text(driver, [
            "span.text-body-small.inline.t-black--light.break-words",
            ".pv-text-details__left-panel span.text-body-small",
        ])
        data["about"] = safe_get_text(driver, [
            "section#about div.inline-show-more-text",
            "section.pv-about-section div.inline-show-more-text",
        ])

        # --- Extract experience section ---
        data["experience"] = ""
        try:
            exp_section = driver.find_elements(By.CSS_SELECTOR, "section[id*='experience'] li")
            exps = []
            for e in exp_section[:5]:
                text = e.text.strip().replace("\n", " | ")
                if text:
                    exps.append(text)
            data["experience"] = " || ".join(exps)
        except Exception:
            pass

        # --- Extract education section ---
        data["education"] = ""
        try:
            edu_section = driver.find_elements(By.CSS_SELECTOR, "section[id*='education'] li")
            edus = []
            for e in edu_section[:3]:
                text = e.text.strip().replace("\n", " | ")
                if text:
                    edus.append(text)
            data["education"] = " || ".join(edus)
        except Exception:
            pass

        print(f"\n🧾 Scraped: {data.get('name', 'Unknown')} ({url})")
        return data

    except WebDriverException as e:
        print(f"❌ Error scraping {url}: {e}")
        return data


# ------------------ WRITE TO CSV ------------------
def append_to_csv(row):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    header = ["profile_url", "name", "headline", "location", "about", "experience", "education"]
    file_exists = os.path.exists(OUTPUT_CSV)
    with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


# ------------------ BULK SCRAPE ------------------
def scrape_profiles(profile_urls, login=True, headless=True, save_csv=True):
    driver = start_driver(headless=headless)
    try:
        if login:
            login_linkedin(driver)
        scraped_data = []
        for url in profile_urls:
            print(f"\n🔎 Processing {url} ...")
            data = scrape_profile(driver, url)
            scraped_data.append(data)
            if save_csv:
                append_to_csv(data)
            time.sleep(4)
        return scraped_data
    finally:
        driver.quit()
        print("\n✅ Scraping completed.")


# ------------------ RUN DIRECTLY ------------------
if __name__ == "__main__":
    PROFILE_URLS = [
        "https://www.linkedin.com/in/arun-srinivasan-33b974223/",
        "https://www.linkedin.com/in/arvind-srinivasan07/",
    ]
    results = scrape_profiles(PROFILE_URLS, login=True, headless=False, save_csv=True)
    print("\n--- SUMMARY ---")
    for r in results:
        print(f"{r.get('name')} → {r.get('headline')}")
