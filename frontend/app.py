import os
import sys
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError

project_root = str(Path(__file__).resolve().parents[1])
if project_root not in sys.path:
    sys.path.insert(0, project_root)

load_dotenv()
st.set_page_config(page_title="AI NLP Project", page_icon="🤖")

try:
    secret_backend_url = st.secrets.get("BACKEND_API_URL")
except StreamlitSecretNotFoundError:
    secret_backend_url = None

backend_url = secret_backend_url or os.getenv("BACKEND_API_URL")
local_inference = not backend_url
if backend_url:
    backend_url = backend_url.rstrip("/")
else:
    from backend.model.sentiment import is_model_loaded, predict_sentiment

st.title("AI NLP Project")
st.write("Metninizi analiz etmek için aşağıya girin.")

if backend_url:
    try:
        health_response = requests.get(f"{backend_url}/health", timeout=3)
        health_response.raise_for_status()
        health = health_response.json()
        if health.get("model_loaded"):
            st.success("Backend ve model hazır.")
        else:
            st.info("Backend çalışıyor. Türkçe duygu analizi modeli ilk istekte yüklenecek.")
    except requests.RequestException as error:
        if backend_url.startswith(("http://127.0.0.1", "http://localhost")):
            local_inference = True
            from backend.model.sentiment import is_model_loaded, predict_sentiment

            st.info(
                "Backend adresi bu sunucuda erişilebilir değil. Analiz Streamlit "
                "sunucusunda yerel modelle devam edecek."
            )
        else:
            st.error(f"Backend'e bağlanılamadı ({backend_url}): {error}")
else:
    if is_model_loaded():
        st.success("Türkçe duygu analizi modeli hazır (Streamlit üzerinde çalışıyor).")
    else:
        st.info(
            "Model Streamlit sunucusunda çalışacak ve ilk analiz isteğinde "
            "Hugging Face'ten indirilecek."
        )

text = st.text_area("Analiz edilecek metin", max_chars=10_000)
if st.button("Analiz et", type="primary"):
    if not text.strip():
        st.warning("Lütfen analiz edilecek bir metin girin.")
    elif local_inference:
        try:
            with st.spinner("Model yükleniyor ve metin analiz ediliyor..."):
                prediction = predict_sentiment(text)
        except (OSError, RuntimeError) as error:
            st.error(f"Türkçe duygu modeli çalıştırılamadı: {error}")
        else:
            st.json(prediction)
    else:
        try:
            response = requests.post(
                f"{backend_url}/predict",
                json={"text": text},
                timeout=180,
            )
        except requests.RequestException as error:
            st.error(f"Analiz isteği başarısız oldu: {error}")
        else:
            if response.ok:
                st.json(response.json())
            else:
                try:
                    detail = response.json().get("detail", response.text)
                except ValueError:
                    detail = response.text
                st.error(f"Analiz yapılamadı (HTTP {response.status_code}): {detail}")
