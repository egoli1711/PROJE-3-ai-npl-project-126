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

## Çalışma kipleri

Varsayılan olarak Streamlit arayüzü duygu analizi modelini kendi sürecinde
çalıştırır. Bu kipte ayrıca FastAPI servisi kurmak gerekmez; model ilk analizde
Hugging Face'ten indirilir ve önbelleğe alınır. `BACKEND_API_URL` ayarlanırsa
arayüz bunun yerine ayrı FastAPI backend'ine istek gönderir. Yerel `.env`
dosyası ve Streamlit Cloud **Settings > Secrets** bu ayarı sağlar:

```toml
BACKEND_API_URL = "https://<public-backend-url>"
```

Streamlit Cloud'da `BACKEND_API_URL` secret'ı eklenmezse arayüz yerel model
kipinde çalışır. Ayar `127.0.0.1` veya `localhost` ise ve backend'e
ulaşılamazsa arayüz otomatik olarak Streamlit içindeki modele geçer; bu
adresler buluttaki ayrı bir backend'e bağlanmaz. Uzak API kullanmak için
erişilebilir bir HTTPS adresi tanımlayın. `.env` ve Streamlit secrets Git'e
eklenmemeli; model ağırlıkları `.gitignore` ile dışarıda tutulmalıdır.

## GitHub ve Streamlit dağıtımı

1. Projeyi GitHub'a yükleyin; `.env`, sanal ortam ve model ağırlıklarını
   yüklemeyin.
2. Streamlit Community Cloud'da depoyu ve `frontend/app.py` giriş dosyasını
   seçin. Bağımlılıklar `frontend/requirements.txt` dosyasından kurulur.
3. `BACKEND_API_URL` secret'ı eklemeyin; uygulama modeli Streamlit sunucusunda
   çalıştırır. İlk analizde model indirilirken bekleyin.

İsteğe bağlı olarak FastAPI'yi ayrı bir Python web servisine (örneğin Render)
dağıtabilirsiniz: build komutu `pip install -r backend/requirements.txt`,
start komutu `python -m uvicorn backend.app:app --host 0.0.0.0 --port $PORT`,
health check yolu `/health`. Ardından Streamlit secrets içine backend'in HTTPS
adresini `BACKEND_API_URL` olarak ekleyin. Her iki kip de aynı model ve
çıkarım fonksiyonlarını kullanır.
