# Seismira Tanıtım & İndirme Web Sitesi

Seismira masaüstü uygulaması için çok sayfalı, sade bir tanıtım ve indirme sitesi.
Kendi başına çalışır: gereken her dosya bu klasörün içindedir.

Yayındaki adres: https://kamtasyaa.github.io/seismira-web/

## Yerelde çalıştırma

Harici paket gerekmez (Python 3.9 veya üstü):

```bash
python3 server.py
```

Tarayıcıda `http://127.0.0.1:8080` adresini açın. Farklı port için: `PORT=9000 python3 server.py`.

## Dosyalar

- `server.py`: Python standart kütüphanesiyle (`http.server`, `json`, `pathlib`) yazılmış sunucu. Statik dosyaları ve iki JSON ucunu (`/api/info`, `/api/scenarios`) sunar. Uygulama sürümü dosyanın başındaki `SURUM` sabitinde tutulur.
- `yayinla.py`: GitHub Pages için `_site/` klasörünü hazırlar (statik dosyalar + iki JSON ucu).
- `.github/workflows/pages.yml`: `main` dalına her gönderimde siteyi yayınlar.
- `veri/scenarios.json`: 12 hazır deprem senaryosu (uygulamanın `data/scenarios/scenarios.json` dosyasının kopyası).
- `static/index.html`: Ana sayfa (tanıtım, uygulama görüntüsü, diğer sayfalara geçiş kartları).
- `static/hakkinda.html`: Proje amacı, eğitim uyarısı ve teknik mimari özeti (`/hakkında.html` adresinden de açılır).
- `static/ozellikler.html`: Bilimsel özellik kartları ve uygulamadan ekran görüntüleri (`/özellikler.html` adresinden de açılır).
- `static/senaryolar.html`: `/api/scenarios` ucundan gelen 12 senaryoluk tablo.
- `static/indir.html`: `/api/info` ucundan gelen indirme kartları ve kurulum notları.
- `static/style.css`: Koyu grafit + kehribar/turuncu tema.
- `static/app.js`: `fetch()` ile iki API ucundan veri çekip yalnızca ilgili sayfadaki kutuları dolduran JavaScript.
- `static/images/`: Uygulamadan alınmış ekran görüntüleri (640 ve 1280 piksel WebP) ve bağlantı önizleme görseli (`paylasim.jpg`).
- `static/favicon.ico`, `static/logo.webp`: Site ikonu ve logo.
- `logo-kaynak.jpg`: Logonun büyük boyutlu kaynak görseli (sitede yayımlanmaz).
