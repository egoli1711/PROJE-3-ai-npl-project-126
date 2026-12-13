# AI NLP Project

Tek depoda FastAPI tabanlı backend ve Streamlit arayüzü.

## Gereksinimler

- Python 3.10 veya üzeri
- Backend ve frontend bağımlılıkları (ayrı `requirements.txt` dosyalarında)

## Yerel kurulum ve çalıştırma

PowerShell'de depo kök dizininden:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
python -m pip install -r backend\requirements.txt
python -m pip install -r frontend\requirements.txt
```

Backend'i bir terminalde başlatın:

```powershell
python -m uvicorn backend.app:app --reload
```

Frontend'i ikinci terminalde başlatın:

```powershell
python -m streamlit run frontend\app.py
```

Backend sağlık kontrolü `http://127.0.0.1:8000/health`, API dokümantasyonu
`http://127.0.0.1:8000/docs` adresindedir. `/predict` uç noktası Türkçe
duygu analizi için `savasy/bert-base-turkish-sentiment-cased` modelini ilk
istekte Hugging Face'ten indirip önbelleğe alır; ilk analiz model indirme
süresince bekleyebilir. Yanıt olumlu/olumsuz etiketi, güven skoru ve model
adını içerir. Model ağırlıkları Git'e eklenmez.

## Yapılandırma

`BACKEND_API_URL`, frontend'in backend adresidir. Yerel kullanımda `.env`
dosyasından okunur. Streamlit Community Cloud dağıtımında uygulamanın
**Settings > Secrets** bölümüne aşağıdaki TOML değerini ekleyin:

```toml
BACKEND_API_URL = "https://<public-backend-url>"
```

`.env` ve Streamlit secrets Git'e eklenmemelidir. Model ağırlıkları da
`.gitignore` ile dışarıda tutulur; dağıtımda bunları uygun bir model deposundan
veya güvenli dosya saklama hizmetinden yükleyin.

## GitHub ve Streamlit dağıtımı

1. Projeyi bir GitHub deposuna yükleyin; `.env`, sanal ortam ve model
   ağırlıklarını yüklemeyin.
2. FastAPI backend'ini internete açık bir Python servisinde dağıtın. Başlatma
   komutu: `python -m uvicorn backend.app:app --host 0.0.0.0 --port $PORT`.
3. Streamlit Community Cloud'da depoyu ve `frontend/app.py` giriş dosyasını
   seçin. Bağımlılıklar `frontend/requirements.txt` dosyasından kurulur.
4. Streamlit uygulamasında `BACKEND_API_URL` secret'ını backend'in HTTPS
   adresine ayarlayın.

Streamlit Community Cloud yalnızca Streamlit arayüzünü barındırır; FastAPI
backend'i ayrıca dağıtılmalıdır. Backend kurulumu `backend/requirements.txt`
dosyasından yapılmalı ve PyTorch'un CPU sürümü ile model ağırlıklarını indirmek
için yeterli bellek ve depolama sağlanmalıdır.
