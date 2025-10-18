from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

options = Options()
options.add_argument("--disable-blink-features=AutomationControlled")
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

driver.get("https://www.amazon.co.jp/-/en/gp/most-wished-for")

WebDriverWait(driver, 20).until(
    EC.presence_of_all_elements_located((By.CSS_SELECTOR, "ul.a-unordered-list.a-nostyle.a-vertical li a"))
)

category_elements = driver.find_elements(By.CSS_SELECTOR, "ul.a-unordered-list.a-nostyle.a-vertical li a")
for elem in category_elements:
    print(f"{elem.text.strip()} -> https://www.amazon.co.jp{elem.get_attribute('href')}")

driver.quit()
