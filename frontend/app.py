import os

import requests
import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError

load_dotenv()

try:
    secret_backend_url = st.secrets.get("BACKEND_API_URL")
except StreamlitSecretNotFoundError:
    secret_backend_url = None

backend_url = (
    secret_backend_url or os.getenv("BACKEND_API_URL") or "http://127.0.0.1:8000"
).rstrip("/")

st.set_page_config(page_title="AI NLP Project", page_icon="🤖")
st.title("AI NLP Project")
st.write("Metninizi analiz etmek için aşağıya girin.")

try:
    health_response = requests.get(f"{backend_url}/health", timeout=3)
    health_response.raise_for_status()
    health = health_response.json()
    if health.get("model_loaded"):
        st.success("Backend ve model hazır.")
    else:
        st.info("Backend çalışıyor. Türkçe duygu analizi modeli ilk istekte yüklenecek.")
except requests.RequestException as error:
    st.error(f"Backend'e bağlanılamadı ({backend_url}): {error}")
    if backend_url.startswith(("http://127.0.0.1", "http://localhost")):
        st.info(
            "Streamlit Cloud'da localhost, Streamlit sunucusunun kendisidir. "
            "FastAPI backend'ini ayrı bir servise dağıtıp Streamlit "
            "Settings > Secrets bölümünde BACKEND_API_URL olarak HTTPS "
            "adresini tanımlayın."
        )

text = st.text_area("Analiz edilecek metin", max_chars=10_000)
if st.button("Analiz et", type="primary"):
    if not text.strip():
        st.warning("Lütfen analiz edilecek bir metin girin.")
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
