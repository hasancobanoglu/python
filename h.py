import streamlit as st
import requests
from bs4 import BeautifulSoup
from transformers import pipeline
import pandas as pd

# Sayfa başlığı
st.set_page_config(page_title="Tehdit Analizi - Hürriyet", layout="wide")
st.title("🧠 Hürriyet.com.tr Manşetlerinde Tehdit Analizi")

# Haberleri çekme fonksiyonu
@st.cache_data(show_spinner=False)
def get_headlines():
    url = "https://www.hurriyet.com.tr"
    response = requests.get(url)
    soup = BeautifulSoup(response.content, "html.parser")
    
    headlines = []
    for link in soup.find_all("a"):
        text = link.text.strip()
        if text and len(text) > 25:
            headlines.append(text)
    return list(set(headlines))[:20]

# Model yükle
@st.cache_resource
def load_model():
    return pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

classifier = load_model()
labels = ["tehdit", "zararsız"]

# Analiz Başlat
if st.button("🔍 Analizi Başlat"):
    st.info("Haberler çekiliyor ve analiz ediliyor...")

    headlines = get_headlines()
    results = []
    for haber in headlines:
        result = classifier(haber, labels)
        label = result["labels"][0]
        score = round(result["scores"][0], 2)
        results.append({"Haber": haber, "Tahmin": label, "Skor": score})

    df = pd.DataFrame(results).sort_values(by="Skor", ascending=False).reset_index(drop=True)

    # Tehdit içerenleri filtrele
    st.subheader("⚠️ Potansiyel Tehdit İçeren Başlıklar")
    st.dataframe(df[df["Tahmin"] == "tehdit"], use_container_width=True)

    # Tüm sonuçlar
    with st.expander("📋 Tüm Başlıklar ve Tahminler"):
        st.dataframe(df, use_container_width=True)
