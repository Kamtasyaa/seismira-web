#!/usr/bin/env python3
"""
GitHub Pages için siteyi _site/ klasörüne hazırlar.

Pages Python çalıştıramaz; yalnızca hazır dosya sunar. Bu yüzden server.py'nin
anlık ürettiği iki JSON yanıtı burada bir kez üretilip dosyaya yazılır.
"""

import json
import shutil

from server import STATIC_DIR, WEB_DIR, build_info, load_scenarios

SITE_DIR = WEB_DIR / "_site"

# 1) static/ klasörünü olduğu gibi kopyala
shutil.rmtree(SITE_DIR, ignore_errors=True)
shutil.copytree(STATIC_DIR, SITE_DIR)

# 2) API yanıtlarını, sunucudaki adresleriyle aynı yola yaz
scenarios = load_scenarios()
responses = {
    "info": build_info(),
    "scenarios": {"count": len(scenarios), "scenarios": scenarios},
}
(SITE_DIR / "api").mkdir()
for name, data in responses.items():
    (SITE_DIR / "api" / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

print(f"Site hazır: {SITE_DIR}")
