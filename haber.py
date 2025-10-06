import requests
from bs4 import BeautifulSoup
from transformers import pipeline
import pandas as pd

# 1. Haberleri Çekme (Manşetler veya Gündem Sayfası)
url = "https://www.hurriyet.com.tr"
response = requests.get(url)
soup = BeautifulSoup(response.content, "html.parser")

# 2. Manşet linklerini çek (class adı zamanla değişebilir, örnek üzerinden ilerleyelim)
headlines = soup.find_all("a", class_="news-title")  # bazı sayfalarda class "news-title" olabilir

haberler = []
for h in headlines:
    if h.text.strip():
        haberler.append(h.text.strip())

# 3. Zero-shot classification için model yükle
classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

labels = ["tehdit", "pkk", "terör", "saldırı", "çatışma", "güvenlik", "siyaset", "ekonomi", "spor", "sağlık"]

# 4. Sınıflandır
results = []
for haber in haberler:
    result = classifier(haber, labels)
    tahmin = result["labels"][0]
    skor = result["scores"][0]
    results.append((haber, tahmin, skor))

# 5. DataFrame ile sonuçları göster
df = pd.DataFrame(results, columns=["Haber", "Tahmin", "Skor"])
print(df.sort_values(by="Skor", ascending=False))
