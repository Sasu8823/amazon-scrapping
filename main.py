from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

import pandas as pd
import datetime
import time
import re
import os

# ===============================
# 日付設定
# ===============================
today = datetime.date.today()
TODAY = today.strftime('%Y%m%d')

# ===============================
# ブラウザ設定 (Headless)
# ===============================
options = Options()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option('excludeSwitches', ['enable-logging'])

# ===============================
# ドライバ起動
# ===============================
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# ===============================
# カテゴリリンク取得
# ===============================
driver.get("https://www.amazon.co.jp/-/en/gp/most-wished-for")
WebDriverWait(driver, 20).until(
    EC.presence_of_all_elements_located((By.CSS_SELECTOR, "ul.a-unordered-list.a-nostyle.a-vertical li a"))
)

# extract name and href
category_elements = driver.find_elements(By.CSS_SELECTOR, "ul.a-unordered-list.a-nostyle.a-vertical li a")
category_links = []
for elem in category_elements:
    name = elem.text.strip()
    href = elem.get_attribute("href")
    full_url = href  # <-- Fix: do not prepend domain
    if name and href:
        category_links.append((name, full_url))
        print(f"{name} -> {full_url}")

# ===============================
# 商品データ取得
# ===============================
# 保存先ファイル（固定ファイル名 or 日付付きもOK）
save_path = os.path.join("E:\\Amazon_scrapping", f"amazon_most_wished_for_all.csv")

# 既にファイルが存在するかチェック（最初のヘッダー用）
is_file_exist = os.path.exists(save_path)


product_list = []

for category_name, category_url in category_links:
    for page_num in range(1, 4):
        url = f"{category_url}?pg={page_num}"
        print(f"\nアクセス中: {category_name} (Page {page_num})")
        driver.get(url)
        time.sleep(2)

        try:
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "ol.a-ordered-list.a-vertical > li"))
            )
            items = driver.find_elements(By.CSS_SELECTOR, "ol.a-ordered-list.a-vertical > li")
        except Exception as e:
            print(f"[SKIP] No items found on page: {e}")
            continue

        # this is for csv 
        print(f"Found {len(items)} items on {category_name} page {page_num}")

        for item in items:
            try:
                name_elem = item.find_element(By.CSS_SELECTOR, 'div[class^="_cDEzb_p13n-sc-css-line-clamp-"]')
                name = name_elem.text.strip()
                print("Product name:", name)  # optional
            except Exception as e:
                print("Name not found:", e)
                name = ""


            try:
                rating_elem = item.find_element(By.CSS_SELECTOR, "span.a-icon-alt")
                rating_text = rating_elem.text.strip()
                rating_match = re.search(r"([\d.]+)", rating_text)
                rating = rating_match.group(1) if rating_match else ""
                print("Product rating:", rating_text)
            except:
                rating = ""

            try:
                reviews = item.find_element(By.CSS_SELECTOR, "span.a-size-small").text.strip()
                print("Product review:", reviews)
            except:
                reviews = ""

            try:
                price = item.find_element(By.CSS_SELECTOR, "span.p13n-sc-price").text.strip()
                print("Product price:", price)
            except:
                price = ""

            try:
                point_text = item.find_element(By.CSS_SELECTOR, "a.pBooks-sf-points-component span.a-size-base.a-color-price").text
                point_match = re.search(r"(\d+)\s*pt\s*\((\d+%)\)", point_text)
                point_amount = point_match.group(1) if point_match else ""
                point_rate = point_match.group(2) if point_match else ""
                print(f"\n point_amount : {point_amount} (point_rate : {point_rate})")
            except:
                point_amount = ""
                point_rate = ""

            # if name:
                row = {
                "カテゴリ": category_name,
                "商品名": name,
                "評価": rating,
                "レビュー数": reviews,
                "価格": price,
                "ポイント数": point_amount,
                "ポイント還元率": point_rate
            }



            df_single = pd.DataFrame([row])

            # Append to CSV immediately
            df_single.to_csv(
                save_path,
                mode='a',
                header=not is_file_exist,
                index=False,
                encoding='utf-8-sig'
            )

            # After first write, don't write header again
            is_file_exist = True

            print("Product archived.")

# ===============================
# 終了処理
# ===============================
driver.quit()
