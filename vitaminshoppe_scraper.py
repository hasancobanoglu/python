import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime

# Marka URL'si örneği (kullanıcı tarafından girilebilir şekilde ayarlanabilir)
BASE_URL = "https://www.vitaminshoppe.com/b/now"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36"}

products = []

def parse_product(card):
    name = card.find("p", class_="product-name")
    price = card.find("span", class_="price")
    old_price = card.find("span", class_="sr-only")
    link_tag = card.find("a", href=True)
    link = f"https://www.vitaminshoppe.com{link_tag['href']}" if link_tag else None

    product_data = {
        "Marka": "Now Foods",
        "Ürün Adı": name.text.strip() if name else "",
        "Normal Fiyat": old_price.text.strip().replace("Was", "") if old_price else "",
        "İndirimli Fiyat": price.text.strip() if price else "",
        "Ürün Linki": link,
        "UPC": "",
        "EAN": ""
    }

    # Ürün detay sayfasından UPC/EAN alma
    if link:
        product_data.update(get_upc_ean(link))

    return product_data

def get_upc_ean(product_url):
    try:
        r = requests.get(product_url, headers=HEADERS)
        soup = BeautifulSoup(r.content, "html.parser")
        upc = ean = ""
        info_rows = soup.select(".product-info-table tr")
        for row in info_rows:
            cells = row.find_all("td")
            if len(cells) == 2:
                label = cells[0].text.strip().lower()
                value = cells[1].text.strip()
                if "upc" in label:
                    upc = value
                if "ean" in label:
                    ean = value
        return {"UPC": upc, "EAN": ean}
    except:
        return {"UPC": "", "EAN": ""}

def scrape_page(url):
    r = requests.get(url, headers=HEADERS)
    soup = BeautifulSoup(r.content, "html.parser")
    product_cards = soup.find_all("div", class_="product-info")
    for card in product_cards:
        product = parse_product(card)
        products.append(product)
    
    # Sonraki sayfa var mı kontrol et
    next_page = soup.select_one("a.pagination__next")
    if next_page and 'href' in next_page.attrs:
        next_url = "https://www.vitaminshoppe.com" + next_page['href']
        scrape_page(next_url)

# Başlat
scrape_page(BASE_URL)

# Excel'e yaz
filename = f"nowfoods_products_{datetime.now().strftime('%Y_%m_%d')}.xlsx"
df = pd.DataFrame(products)
df.to_excel(filename, index=False)

print(f"{len(products)} ürün kaydedildi: {filename}")
