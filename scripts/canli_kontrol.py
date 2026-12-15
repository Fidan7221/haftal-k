"""Hafta 15 — Savunmadan önce canlı sitenin ayakta olduğunu kontrol eder.

Kullanım:  python scripts/canli_kontrol.py [adres]
Varsayılan adres: https://tarladan-sofraya.onrender.com

Yalnızca herkese açık sayfaları okur (GET); giriş yapmaz, hiçbir şey değiştirmez, parola istemez.
Render'ın ücretsiz planında site boşta uyur; ilk istek 1 dakika sürebilir, bu yüzden zaman aşımı uzun.
"""
import re
import sys

import requests

DEFAULT_URL = "https://tarladan-sofraya.onrender.com"
PAGES = [  # (adres, sayfada olması gereken metin)
    ("/", "Tarladan Sofraya"),
    ("/ilanlar", "Pazar"),
    ("/hal-fiyatlari", "Hal"),
    ("/auth/login", "Giriş"),
    ("/auth/register", "Kayıt"),
]


def check(base_url):
    """Her sayfayı açar; (adres, başarılı mı, açıklama) listesi ve sitedeki sürümü döndürür."""
    results, version = [], None
    for path, expected in PAGES:
        try:
            response = requests.get(base_url + path, timeout=90)
        except requests.RequestException as error:
            results.append((path, False, f"bağlanılamadı: {type(error).__name__}"))
            continue
        ok = response.status_code == 200 and expected in response.text
        results.append((path, ok, f"HTTP {response.status_code}" + ("" if ok else f", '{expected}' yok")))
        found = re.search(r"v(\d+\.\d+\.\d+)", response.text)
        version = version or (found and found.group(1))
    return results, version


def main():
    base_url = (sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL).rstrip("/")
    print(f"Kontrol ediliyor: {base_url} (uyuyorsa ilk istek 1 dk sürebilir)")
    results, version = check(base_url)
    for path, ok, note in results:
        print(f"  {'TAMAM' if ok else 'HATA '}  {path:<16} {note}")
    print(f"Sitedeki sürüm: {version or 'bulunamadı'}")
    failed = sum(not ok for _, ok, _ in results)
    print("Sonuç: her şey çalışıyor." if not failed else f"Sonuç: {failed} sayfada sorun var.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
