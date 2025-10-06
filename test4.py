from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
from datetime import datetime
import time

# Chrome ayarları
options = Options()
options.add_argument('--headless')  # Tarayıcıyı arka planda çalıştırmak için
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')

# ChromeDriver'ı başlat
browser = webdriver.Chrome(options=options)

BASE_URL = "https://www.vitaminshoppe.com/search?query=now"
products = []

def get_upc_ean(product_url):
    browser.get(product_url)
    time.sleep(2)
    upc = ean = ""
    try:
        rows = browser.find_elements(By.CSS_SELECTOR, ".product-info-table tr")
        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) == 2:
                label = cells[0].text.strip().lower()
                value = cells[1].text.strip()
                if "upc" in label:
                    upc = value
                if "ean" in label:
                    ean = value
    except Exception as e:
        print(f"UPC/EAN alınırken hata: {e}")
    return {"UPC": upc, "EAN": ean}

def scrape_page(url):
    browser.get(url)
    try:
        # Ürünlerin listelendiği container görünene kadar bekle
        WebDriverWait(browser, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "li.product-list__item"))
        )
    except Exception as e:
        print(f"Ürünler yüklenemedi veya sayfa yapısı değişti: {e}")
        return

    product_cards = browser.find_elements(By.CSS_SELECTOR, "li.product-list__item")
    print(f"{len(product_cards)} ürün bulundu: {url}")

    for card in product_cards:
        try:
            name = card.find_element(By.CSS_SELECTOR, "p.product-name").text.strip()
            price = card.find_element(By.CSS_SELECTOR, "span.product-price__sale-price").text.strip()
            link = card.find_element(By.CSS_SELECTOR, "a.product-list__product-link").get_attribute("href")

            product_data = {
                "Marka": "Now Foods",
                "Ürün Adı": name,
                "İndirimli Fiyat": price,
                "Ürün Linki": link,
                "UPC": "",
                "EAN": ""
            }

            if link:
                product_data.update(get_upc_ean(link))

            products.append(product_data)
        except Exception as e:
            print(f"Ürün işlenirken hata: {e}")
            continue

    # Sonraki sayfa
    try:
        next_button = browser.find_element(By.CSS_SELECTOR, "a.pagination__next")
        if next_button:
            next_url = next_button.get_attribute("href")
            scrape_page(next_url)
    except:
        pass

# Tarama işlemini başlat
scrape_page(BASE_URL)

# Excel'e kaydet
filename = f"nowfoods_products_{datetime.now().strftime('%Y_%m_%d')}.xlsx"
df = pd.DataFrame(products)
df.to_excel(filename, index=False)

print(f"{len(products)} ürün kaydedildi: {filename}")

# Tarayıcıyı kapat
browser.quit()
