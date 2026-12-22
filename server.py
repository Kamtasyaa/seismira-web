#!/usr/bin/env python3
"""
Seismira Tanıtım & İndirme Sitesi — Basit Python Sunucusu
---------------------------------------------------------
Bu dosya iki işi yapar:
1) static/ klasöründeki HTML sayfalarını, CSS, JS ve resim dosyalarını
   tarayıcıya gönderir.
2) veri/scenarios.json dosyasındaki deprem senaryolarını ve indirme
   bilgilerini JSON olarak verir (/api/scenarios ve /api/info).

Neden Flask veya Django yerine Python'ın kendi http.server modülü?
- Hiçbir ek paket (pip install) kurmaya gerek yoktur.
- Tek dosyadır; satır satır okunup kolayca anlatılabilir.

İnternette nasıl yayında? GitHub Pages ile. Pages Python çalıştırmadığı
için yayın sırasında yayinla.py, buradaki fonksiyonlarla iki JSON dosyasını
hazır olarak üretir. Bu sunucu yalnızca yerelde (127.0.0.1) kullanılır.
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse
import json
import mimetypes
import os

# Dosya yollarını tanımlıyoruz (bu dosyanın bulunduğu klasöre göre)
WEB_DIR = Path(__file__).resolve().parent
STATIC_DIR = WEB_DIR / "static"
SCENARIOS_FILE = WEB_DIR / "veri" / "scenarios.json"

# Uygulamanın güncel sürümü. Yeni sürüm çıkınca yalnızca burası değişir;
# indirme bağlantıları ve sayfalardaki sürüm yazısı buradan üretilir.
SURUM = "0.1.11"

# İndirme kartları: (platform adı, dosya adının sonu, kurulum notu)
PLATFORMLAR = [
    ("Windows (64-bit)", "windows-x86_64.zip", "İmzasız derleme: Ek bilgi → Yine de çalıştır"),
    ("Linux (x86_64)", "linux-x86_64.tar.gz", "Arşivi açıp ./seismira ile çalıştırın"),
    ("macOS (Apple Silicon)", "macos-arm64.zip", "M serisi Mac — Gizlilik ve Güvenlik → Yine de Aç"),
    ("macOS (Intel)", "macos-x86_64.zip", "x86_64 Mac — Gizlilik ve Güvenlik → Yine de Aç"),
]

# Tarayıcıya Türkçe karakterli adres yazılırsa gerçek dosya adına yönlendirir
SAYFA_YONLENDIRMELERI = {
    "/": "/index.html",
    "/hakkında.html": "/hakkinda.html",
    "/özellikler.html": "/ozellikler.html",
}

# Senaryo kimliklerinin Türkçe başlık ve ülke karşılıkları
SCENARIO_TITLES = {
    "kahramanmaras2023": ("2023 Kahramanmaraş", "Türkiye"),
    "izmit1999": ("1999 İzmit (Gölcük)", "Türkiye"),
    "duzce1999": ("1999 Düzce", "Türkiye"),
    "elazig2020": ("2020 Elazığ (Sivrice)", "Türkiye"),
    "samos2020": ("2020 Sisam / İzmir", "Ege Denizi"),
    "kumamoto2016": ("2016 Kumamoto", "Japonya"),
    "kobe1995": ("1995 Kobe", "Japonya"),
    "ridgecrest2019": ("2019 Ridgecrest", "ABD"),
    "tohoku2011": ("2011 Tōhoku", "Japonya"),
    "noto2024": ("2024 Noto Yarımadası", "Japonya"),
    "maule2010": ("2010 Maule", "Şili"),
    "puebla2017": ("2017 Puebla", "Meksika"),
}


def build_downloads() -> list[dict]:
    """Her platform için GitHub sürüm sayfasındaki indirme bağlantısını hazırlar."""
    downloads = []
    for platform, suffix, note in PLATFORMLAR:
        file_name = f"seismira-v{SURUM}-{suffix}"
        downloads.append(
            {
                "platform": platform,
                "file": file_name,
                "size": "~760 MB",
                "note": note,
                "url": f"https://github.com/Kamtasyaa/seismira/releases/download/v{SURUM}/{file_name}",
            }
        )
    return downloads


def build_info() -> dict:
    """/api/info yanıtını hazırlar."""
    return {
        "name": "Seismira",
        "version": SURUM,
        "license": "GPL-3.0-or-later",
        "downloads": build_downloads(),
    }


def load_scenarios() -> list[dict]:
    """veri/scenarios.json dosyasını okur ve tablo için özet liste hazırlar."""
    raw = json.loads(SCENARIOS_FILE.read_text(encoding="utf-8"))
    items = []
    for s in raw.get("scenarios", []):
        title, region = SCENARIO_TITLES.get(s["id"], (s["id"], "-"))
        items.append(
            {
                "id": s["id"],
                "title": title,
                "region": region,
                "mw": s["mw"],
                "depth_km": s["depth_km"],
                "setting": s.get("setting", "crust"),
                "usgs_id": s.get("usgs_id", ""),
            }
        )
    return items


class SeismiraSiteHandler(BaseHTTPRequestHandler):
    """Tarayıcıdan gelen her HTTP GET isteğini karşılayan sınıf."""

    def log_message(self, format: str, *args) -> None:
        # Terminalde hangi sayfanın istendiğini gösterir
        print(f"[HTTP] {self.address_string()} - {format % args}")

    def send_json(self, status: int, data: dict) -> None:
        """Python sözlüğünü JSON metnine çevirip tarayıcıya gönderir."""
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, file_path: Path) -> None:
        """Diskteki bir HTML, CSS, JS veya resim dosyasını tarayıcıya gönderir."""
        if not file_path.is_file():
            self.send_json(404, {"error": "Dosya bulunamadı."})
            return
        mime_type, _ = mimetypes.guess_type(str(file_path))
        content = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mime_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self) -> None:
        """Tarayıcı bir sayfa veya veri istediğinde çalışan ana fonksiyon."""
        # Adresteki Türkçe karakterleri (ör. %C4%B1 -> ı) düzeltip temiz yolu alırız
        path = unquote(urlparse(self.path).path)

        # 1) Sürüm ve indirme linkleri API'si (indir.html ve üst menü bunu okur)
        if path == "/api/info":
            self.send_json(200, build_info())
            return

        # 2) 12 hazır senaryo API'si (senaryolar.html bunu okur)
        if path == "/api/scenarios":
            try:
                scenarios = load_scenarios()
                self.send_json(200, {"count": len(scenarios), "scenarios": scenarios})
            except OSError as exc:
                self.send_json(500, {"error": f"Senaryolar okunamadı: {exc}"})
            return

        # 3) Statik dosyalar (HTML sayfaları, style.css, app.js, images/ içindeki resimler)
        mapped_path = SAYFA_YONLENDIRMELERI.get(path, path)
        rel_path = mapped_path.lstrip("/")
        target = (STATIC_DIR / rel_path).resolve()

        # Güvenlik: "../" gibi hilelerle static/ klasörünün dışına çıkılmasını engeller
        if not target.is_relative_to(STATIC_DIR):
            self.send_json(403, {"error": "Geçersiz yol."})
            return

        self.send_file(target)


def main() -> None:
    """Sunucuyu varsayılan olarak 127.0.0.1:8080'de başlatır."""
    port = int(os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer(("127.0.0.1", port), SeismiraSiteHandler)
    print(f"Seismira Web Sitesi çalışıyor: http://127.0.0.1:{port}")
    print("Durdurmak için Ctrl+C tuşlarına basın.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapatılıyor...")
        server.server_close()


if __name__ == "__main__":
    main()
