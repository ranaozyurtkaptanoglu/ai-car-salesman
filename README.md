# AI Car Salesman

Streamlit ile yapılmış, RAG tabanlı bir araba satış asistanı.

- **Retrieve:** Kullanıcının sorusuna en yakın 3 araba ChromaDB'den (`cars_db`) bulunur.
- **Generate:** Bulunan arabalar OpenRouter üzerinden bir dil modeline verilir; model yalnızca bu bilgilere dayanarak cevap yazar.
- **Text to Speech:** Cevap gTTS ile sesli okunur.

## Çalıştırma

```
pip install -r requirements.txt
streamlit run app.py
```

API anahtarı koda yazılmaz. Yerelde `.env` dosyasına, Streamlit Cloud'da **Secrets** bölümüne şu satır eklenir:

```
OPENROUTER_API_KEY="..."
```
