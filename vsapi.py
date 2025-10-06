import requests
import pandas as pd
from datetime import datetime

def get_products_from_api(query, page=1):
    url = f"https://www.vitaminshoppe.com/api/products/search?query={query}&page={page}&pageSize=50"
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Referer": "https://www.vitaminshoppe.com/",
        "Origin": "https://www.vitaminshoppe.com",
    }
    response = requests.get(url, headers=headers)

    print(f"Status Code: {response.status_code}")
    print(f"Response Text:\n{response.text[:500]}")  # İlk 500 karakteri yazdır

    try:
        data = response.json()
    except Exception as e:
        print(f"JSON decode hatası: {e}")
        return []

    products = []
    for item in data.get('products', []):
        name = item.get('name')
        price = item.get('price', {}).get('salePrice') or item.get('price', {}).get('listPrice')
        link = "https://www.vitaminshoppe.com" + item.get('seoUrl')
        upc = item.get('upc')
        ean = item.get('ean')

        products.append({
            "Marka": "Now Foods",
            "Ürün Adı": name,
            "İndirimli Fiyat": price,
            "Ürün Linki": link,
            "UPC": upc,
            "EAN": ean
        })

    return products

if __name__ == "__main__":
    products = get_products_from_api("now")

    if not products:
        print("Ürün bulunamadı.")
    else:
        filename = f"nowfoods_products_api_{datetime.now().strftime('%Y_%m_%d')}.xlsx"
        df = pd.DataFrame(products)
        df.to_excel(filename, index=False)
        print(f"{len(products)} ürün kaydedildi: {filename}")
