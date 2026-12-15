# Tarladan Sofraya — Çiftçi Doğrudan Satış ve Fiyat Takip Platformu

[![Testler](https://github.com/Fidan7221/haftal-k/actions/workflows/testler.yml/badge.svg)](https://github.com/Fidan7221/haftal-k/actions/workflows/testler.yml)

Üreticinin (çiftçinin) ürünlerini aracısız sattığı, müşterinin doğrudan üreticiden aldığı ve hal fiyatlarının
takip edilebildiği bir web uygulaması. Bilgisayar Uygulamaları I — Proje Tabanlı Ders, Bingöl Üniversitesi
Bilgisayar Programcılığı.

- **Canlı adres:** https://tarladan-sofraya.onrender.com (ilk açılış 30-50 sn sürebilir; ücretsiz sunucu uyur)
- **Sürüm:** `v1.0.0` (final) · [değişiklik günlüğü](CHANGELOG.md)
- **Teknoloji:** Python 3.12+ · Flask 3 · SQLAlchemy 2 · Alembic · Jinja2 + Bootstrap 5 · pytest ·
  SQLite (yerel) / PostgreSQL (canlı, Neon) · Render

## İçindekiler
[Özellikler](#özellikler) · [Hızlı kurulum](#hızlı-kurulum) · [Ortam değişkenleri](#ortam-değişkenleri) ·
[Komutlar](#komutlar) · [Testler](#testler) · [Canlıya alma](#canlıya-alma) · [Proje yapısı](#proje-yapısı) ·
[Belgeler](#belgeler) · [Sorun giderme](#sorun-giderme) · [Haftalara göre durum](#haftalara-göre-durum)

## Özellikler

| Kim | Ne yapabilir |
|---|---|
| **Herkes** | Pazar'da ilanları arar ve süzer, ürün sayfasında üretici itibarını ve "Satın aldı" etiketli yorumları görür, hal fiyatlarını takip eder |
| **Müşteri** | Sepet, sipariş, kartla ödeme (test modu), sipariş takibi, teslim alınan ürünü değerlendirme, bildirimler |
| **Üretici** | Ürün ve fotoğraf, stok, ilan açma, gelen siparişleri kargolama, **yapay zekâ destekli satış zamanı önerisi**, satış raporu (grafik, CSV), değerlendirmeler, bildirimler |
| **Yönetici** | Panel özeti, kategoriler, tüm siparişler, değerlendirme moderasyonu, hal fiyatı güncelleme, platform satış raporu, yapay zekâ günlüğü |

Öne çıkan teknik özellikler: katmanlı mimari, rol ve sahiplik kontrolü, CSRF, hatalı giriş kilidi, zaman aşımı ve
yeniden deneme yapan dış servis katmanı, yapay zekâ çıktısını doğrulama ve kural tabanlı yedek öneri, 300+ otomatik test.

## Hızlı kurulum

**Gereksinimler:** [Python 3.12 veya üstü](https://www.python.org/downloads/) ve Git. İnternet yalnızca paket
kurulumu için gerekir; uygulama varsayılan olarak sahte (test) ödeme, fiyat ve yapay zekâ servisleriyle çalışır.

```bash
git clone https://github.com/Fidan7221/haftal-k.git tarladan-sofraya
cd tarladan-sofraya
python -m venv venv
```

Sanal ortamı açın:

| Windows (PowerShell / CMD) | macOS / Linux |
|---|---|
| `venv\Scripts\activate` | `source venv/bin/activate` |

```bash
pip install -r requirements.txt
```

`.env` dosyasını oluşturun ve içindeki `SECRET_KEY`'i değiştirin (`DEMO_PASSWORD`'e de bir parola yazarsanız demo
hesaplar oluşur):

| Windows | macOS / Linux |
|---|---|
| `copy .env.example .env` | `cp .env.example .env` |

Rastgele bir `SECRET_KEY` üretmek için: `python -c "import secrets; print(secrets.token_hex(32))"`

```bash
flask db upgrade                 # tabloları oluşturur (instance/app.db)
flask seed-db                    # roller ve kategoriler
flask seed-demo                  # demo hesaplar ve ilanlar (.env'de DEMO_PASSWORD gerekir)
flask fetch-prices --days 60     # örnek hal fiyatları (yapay zekâ önerisi bunlara bakar)
python run.py                    # http://127.0.0.1:5000
```

**Demo hesaplar** (`flask seed-demo` sonrası, parola `.env`'deki `DEMO_PASSWORD`): `musteri@example.com`,
`uretici1@example.com`, `yonetici@example.com`. Ya da **Kayıt Ol** ile müşteri veya üretici hesabı açın.
Yönetici hesabı formdan açılamaz: `flask create-admin`.

**Test ödemesi:** kart `4111 1111 1111 1111`, son kullanma ileri bir tarih (ör. `12/30`), CVC `123`.
Reddedilen ödeme için `4000 0000 0000 0002`.

## Ortam değişkenleri

Yerelde `.env` dosyasından, canlıda Render panelinden okunur ([`config.py`](config.py)). **Gizli değerler asla koda
veya git'e yazılmaz;** `.env` dosyası `.gitignore`'dadır.

| Değişken | Varsayılan | Açıklama |
|---|---|---|
| `FLASK_APP` | — | `run.py` (flask komutları için) |
| `FLASK_ENV` | `development` | `development` / `production` (canlıda DEBUG kapalı, çerezler yalnızca HTTPS) |
| `SECRET_KEY` | geliştirme anahtarı | Oturum çerezlerini imzalar. **Canlıda zorunlu**; yoksa uygulama bilerek açılmaz |
| `DATABASE_URL` | boş → SQLite `instance/app.db` | PostgreSQL adresi (`postgresql://...`) |
| `DEMO_PASSWORD` | boş → demo yok | Demo hesapların parolası (en az 8 karakter) |
| `USE_MOCK_APIS` | `1` | `1`: sahte ödeme/fiyat servisi; `0`: aşağıdaki gerçek API'ler |
| `PRICE_API_URL`, `PRICE_API_KEY` | boş | Gerçek hal fiyatı API'si |
| `PAYMENT_API_URL`, `PAYMENT_API_KEY`, `PAYMENT_SECRET_KEY` | boş | Gerçek ödeme API'si |
| `GEMINI_API_KEY` | boş | Google Gemini (ücretsiz katman) — yapay zekâ önerisi |
| `ANTHROPIC_API_KEY` | boş | Anthropic Claude (ücretli) — Gemini yerine |
| `AI_PROVIDER` | anahtara göre | `gemini` / `anthropic` |
| `AI_MODEL` | `gemini-3.5-flash-lite` / `claude-opus-5-5` | Model adı |
| `AI_ENABLED` | `1` | `0`: anahtar olsa bile yapay zekâ kapalı |

Yapay zekâ anahtarı yoksa satış zamanı önerisi **kural tabanlı** (doğrusal regresyon) çalışır; uygulamanın geri kalanı etkilenmez.

## Komutlar

| Komut | Ne yapar |
|---|---|
| `flask db upgrade` | Veritabanını son şemaya yükseltir (`migrations_flask/`) |
| `flask seed-db` | Rolleri ve kategorileri ekler (tekrar çalıştırmak güvenli) |
| `flask seed-demo` | Demo hesap, ürün ve ilanları ekler (`DEMO_PASSWORD` gerekir) |
| `flask remove-demo-listings` | Demo üreticilerin ilanlarını Pazar'dan kaldırır |
| `flask create-admin` | Yönetici hesabı oluşturur |
| `flask fetch-prices --days 60` | Hal fiyatlarını çeker (olan günleri tekrar çekmez; `--force`) |
| `flask recompute-reputation` | Üretici itibar puanlarını yeniden hesaplar |
| `python run.py` | Geliştirme sunucusu: http://127.0.0.1:5000 |
| `python -m scripts.er_diyagrami --yaz` | ER diyagramını modellerden yeniden üretir |
| `python scripts/canli_kontrol.py` | Canlı sitenin sayfalarını açar, sürümü yazar (giriş yapmaz, bir şey değiştirmez) |
| `python build_exe.py` | Windows masaüstü sürümü (`dist/TarladanSofraya/`) |

## Testler

```bash
python -m pytest                     # tüm testler
python -m pytest -m unit             # yalnızca birim testleri (hızlı)
python -m pytest -m integration      # yalnızca entegrasyon testleri
python -m pytest --cov=app           # kapsam raporu
```

Testler internete çıkmaz ve anahtar istemez (sahte servisler). GitHub'da her push'ta otomatik çalışır (yukarıdaki rozet).
Ayrıntı: [docs/HAFTA13_TEST_HATA_AYIKLAMA.md](docs/HAFTA13_TEST_HATA_AYIKLAMA.md).

## Canlıya alma

Web servisi Render'da (`render.yaml`), veritabanı Neon'da. `main` dalına push → Render kendiliğinden yeniden kurar ve
açılışta `flask db upgrade` çalıştırır. Sıfırdan kurulum, ortam değişkenleri ve sık sorunlar:
**[docs/CANLI_YAYIN.md](docs/CANLI_YAYIN.md)**.

## Proje yapısı

```
app/
  routes/         adresler ve sayfalar (modül başına bir Blueprint)
  forms/          formlar ve ilk doğrulama
  templates/      HTML (Jinja2)          static/  CSS, JS, örnek görseller
  services/       iş kuralları           ai/      trend ve yapay zekâ önerisi
  integrations/   dış servisler (HTTP katmanı, fiyat, ödeme)
  repositories/   sorgular               models/  tablolar
migrations_flask/ veritabanı migration'ları
tests/            otomatik testler
docs/             teknik belgeler ve haftalık raporlar
config.py  run.py  gunicorn.conf.py  render.yaml  masaustu.py
```

Katmanların görevleri ve bir isteğin yolculuğu: [docs/MIMARI.md](docs/MIMARI.md).

## Belgeler

**Teknik:** [Mimari](docs/MIMARI.md) · [Veri modeli (ER)](docs/ER_DIYAGRAMI.md) · [Adresler ve API](docs/API.md) ·
[Dağıtım](docs/CANLI_YAYIN.md) · [Güvenlik notu](docs/GUVENLIK_NOTU.md) · [Erişilebilirlik ve kullanılabilirlik](docs/HAFTA14_DOKUMANTASYON_DAGITIM.md#4-arayüz-ve-kullanılabilirlik-iyileştirmeleri)

**Sunum ve süreç:** [Final ve savunma](docs/HAFTA15_FINAL_SAVUNMA.md) · [Demo senaryosu](docs/DEMO_SENARYOSU.md) · [AI kullanım günlüğü](docs/AI_KULLANIM_GUNLUGU.md) ·
[Değişiklik günlüğü](CHANGELOG.md) · [İlerleme raporu (Hafta 8)](docs/ILERLEME_RAPORU.md)

## Sorun giderme

| Sorun | Çözüm |
|---|---|
| `flask` komutu bulunamadı / uygulama bulunamadı | Sanal ortam açık mı? `.env` dosyası var mı (`FLASK_APP=run.py`)? |
| `no such table` | `flask db upgrade` çalıştırın |
| Eski `instance/app.db` ile `table already exists` | Bir kez `flask db stamp head`, sonra `flask db upgrade` |
| Demo hesaplarla giriş olmuyor | `.env`'de `DEMO_PASSWORD` dolu mu? Sonra `flask seed-demo` |
| Satış zamanı önerisi "kural tabanlı" | Normal: yapay zekâ anahtarı yoksa böyle çalışır. `GEMINI_API_KEY` ekleyin |
| Öneri sayfası "fiyat yok" diyor | `flask fetch-prices --days 60` |
| Canlıda ilk açılış yavaş / 503 | Ücretsiz sunucu uykudan uyanıyor; 30-50 sn bekleyip yenileyin |

## Haftalara göre durum

| Hafta | Konu | Nerede |
|---|---|---|
| 3 | Kurulum, mimari, veri modeli | `docs/MIMARI.md`, `docs/ER_DIYAGRAMI.md` |
| 4 | Veritabanı tasarımı ve veri erişim katmanı (Node.js alıştırması) | `migrations/*.sql`, `src/`, [`docs/HAFTA4_VERITABANI.md`](docs/HAFTA4_VERITABANI.md) |
| 5 | Kullanıcı yönetimi ve kimlik doğrulama | `app/services/auth_service.py`, `app/utils/decorators.py`, `docs/GUVENLIK_NOTU.md` |
| 6 | Üretici ve ürün kaydı | `app/services/producer_service.py`, `app/routes/producer_routes.py`, `docs/MODUL_URETICI_URUN.md` |
| 7 | İlan, sepet, sipariş + canlı yayın | `listing_service.py`, `cart_service.py`, `order_service.py`, `render.yaml`, `docs/MODUL_ILAN_SEPET_SIPARIS.md` |
| 8 | **Vize:** entegrasyon, hata giderme, ara sürüm `v0.8.0` | `tests/test_integration.py`, `docs/HAFTA8_ARA_SURUM.md`, `docs/SOZLU_HAFTA8.md` |
| 9 | Harici API: hal fiyatı + ödeme, hata yönetimi `v0.9.0` | `app/integrations/`, `docs/HAFTA9_API_ENTEGRASYONU.md` |
| 10 | Yapay zekâ: fiyat trendi ve satış zamanı önerisi `v0.10.x` | `app/ai/`, `app/services/ai_service.py`, `docs/HAFTA10_YAPAY_ZEKA.md` |
| 11 | Değerlendirme ve itibar `v0.11.0` | `app/services/review_service.py`, `docs/HAFTA11_DEGERLENDIRME_ITIBAR.md` |
| 12 | Satış raporu ve bildirimler `v0.12.x` | `report_service.py`, `notification_service.py`, `docs/HAFTA12_RAPOR_BILDIRIM.md` |
| 13 | Test ve hata ayıklama `v0.13.x` | `tests/`, `.github/workflows/testler.yml`, `docs/HAFTA13_TEST_HATA_AYIKLAMA.md` |
| 14 | Dokümantasyon, arayüz iyileştirme, dağıtım hazırlığı `v0.14.0` | Bu README, `docs/API.md`, `docs/HAFTA14_DOKUMANTASYON_DAGITIM.md` |
| 15 | Final entegrasyon ve savunma hazırlığı **`v1.0.0`** | `tests/test_final_e2e.py`, `docs/HAFTA15_FINAL_SAVUNMA.md`, `docs/DEMO_SENARYOSU.md` |

## Not

Demo verileri uydurmadır (KVKK): e-postalar `example.com` alan adında, gerçek kişisel veri yok. Ödeme test modunda,
hal fiyatları örnek veridir (ekranda belirtilir). Projede yapay zekâdan nasıl yararlanıldığı:
[docs/AI_KULLANIM_GUNLUGU.md](docs/AI_KULLANIM_GUNLUGU.md).
