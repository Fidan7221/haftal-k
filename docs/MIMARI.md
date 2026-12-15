# Mimari

**Proje:** Tarladan Sofraya — Çiftçi Doğrudan Satış ve Fiyat Takip Platformu
**Teknoloji:** Python 3.12 + Flask 3, SQLAlchemy 2 (ORM), Alembic (migration), Jinja2 + Bootstrap 5, pytest
**Çalışma ortamları:** yerel (SQLite) · canlı (Render web servisi + Neon PostgreSQL) · masaüstü (.exe, SQLite)

> Hafta 3'te kurulan katmanlı yapı aynen korunuyor. Bu belge Hafta 14'te projenin bugünkü hâline göre
> güncellendi (harici servisler, yapay zekâ, değerlendirme, rapor, bildirim). Veri modeli: [ER_DIYAGRAMI.md](ER_DIYAGRAMI.md),
> adresler ve komutlar: [API.md](API.md), dağıtım: [CANLI_YAYIN.md](CANLI_YAYIN.md).

## 1. Katmanlar ve dış servisler

```
 Tarayıcı (müşteri / üretici / yönetici)
        │  HTTP (GET; POST + CSRF anahtarı)
        ▼
┌──────────────────────────────────────────────────────────────┐
│ SUNUM          app/routes/     hangi adres, hangi sayfa, yetki │
│                app/forms/      form alanları + ilk doğrulama   │
│                app/templates/  HTML (Jinja2), app/static/      │
└──────────────────────────────┬───────────────────────────────┘
                               ▼
┌──────────────────────────────────────────────────────────────┐
│ İŞ             app/services/   iş kuralları (asıl doğrulama)   │
│                app/ai/         trend + yapay zekâ önerisi      │
│                app/utils/      rol dekoratörü, fotoğraf        │
└───────────────┬──────────────────────────────┬───────────────┘
                ▼                              ▼
┌──────────────────────────────┐  ┌────────────────────────────┐
│ VERİ  app/repositories/      │  │ ENTEGRASYON app/integrations│
│       app/models/            │  │  http.py (timeout, 429,    │
└───────────────┬──────────────┘  │  yeniden deneme), fiyat,   │
                ▼                 │  ödeme                     │
   SQLite (yerel) / PostgreSQL    └─────────────┬──────────────┘
   (canlı: Neon)                                ▼
                                   Hal fiyatı API · Ödeme API ·
                                   Google Gemini / Anthropic Claude
                                   (testlerde ve varsayılan: sahte)
```

**Kurallar**
- Her katman yalnızca bir alttakini çağırır. Rota SQL yazmaz, servisi çağırır; servis veriye repository üzerinden ulaşır.
- **Rotalar dış servise doğrudan istek atmaz.** Fiyat, ödeme ve yapay zekâ çağrıları servis → `app/integrations/http.py`
  üzerinden gider: her istekte zaman aşımı var, hatalar tek tip (`IntegrationError`), kullanıcıya güvenli Türkçe mesaj gösterilir.
- **Doğrulama üç katmanda:** form (hızlı geri bildirim), servis (asıl kural; form atlanabilir), veritabanı kısıtı (son savunma).

## 2. Neden katmanlı mimari?

- **Sorumluluk ayrımı:** Arayüzü değiştirmek iş kurallarını bozmaz; SQLite'tan PostgreSQL'e geçmek rotaları etkilemedi.
- **Test kolaylığı:** Kurallar servislerde olduğu için HTTP olmadan birim testi yazılabiliyor (Hafta 13: 128 birim testi).
- **Güvenlik:** Yetki ve doğrulama sunucu tarafında, servis ve dekoratörde yapılır; yalnızca arayüze bırakılmaz.
- **Değiştirilebilirlik:** Sahte ödeme servisinden gerçeğine, Claude'dan Gemini'ye geçiş yalnızca bir ayar
  (`USE_MOCK_APIS`, `AI_PROVIDER`); servis kodu değişmez.

Kaçınılan hata: Her şeyi tek dosyada/katmanda toplamak (ör. SQL'i ya da dış API çağrısını doğrudan rotaya yazmak).

## 3. Modüller

| Modül | Rota | Servis | Ne yapar | Hafta |
|---|---|---|---|---|
| Kimlik doğrulama | `auth_routes` | `auth_service`, `login_limiter` | Kayıt, giriş, roller, 5 hatada 5 dk kilit | 5 |
| Üretici ve ürün | `producer_routes` | `producer_service`, `category_service` | Profil, ürün, stok, fotoğraf | 6 |
| İlan / Pazar | `listing_routes` | `listing_service` | İlan aç/düzenle/kapat, herkese açık pazar | 7 |
| Sepet | `cart_routes` | `cart_service` | Sepet, miktar kuralları, sepetten siparişe | 7 |
| Sipariş | `order_routes` | `order_service` | Durum makinesi (ödendi → kargoda → teslim / iptal) | 7 |
| Yönetici | `admin_routes` | (çeşitli) | Panel, kategoriler, siparişler, moderasyon, AI günlüğü | 6, 8, 11 |
| Ödeme | `order_routes.pay` | `payment_service` + `integrations/payment_api` | Kartla ödeme, iade, test modu | 9 |
| Hal fiyatları | `price_routes` | `price_service` + `integrations/price_api` | Fiyat çekme, liste | 9 |
| Satış zamanı önerisi | `price_routes.suggestion` | `ai_service` + `ai/trend`, `ai/llm_advisor` | Regresyon + yapay zekâ önerisi, doğrulama | 10 |
| Değerlendirme ve itibar | `order_routes`, `producer_routes`, `admin_routes` | `review_service` | Puan/yorum, Bayes itibarı, kötüye kullanım önleme | 11 |
| Rapor ve bildirim | `report_routes` | `report_service`, `notification_service` | Satış raporu, CSV, bildirimler | 12 |

## 4. Klasör yapısı

| Klasör / dosya | Katman | İçerik |
|---|---|---|
| `app/__init__.py` | — | Uygulama fabrikası (`create_app`), şablon filtreleri, `flask` komutları |
| `app/routes/` | Sunum | Modül başına bir Blueprint |
| `app/forms/` | Sunum | WTForms formları (CSRF dahil) |
| `app/templates/` | Sunum | Rol/modül başına alt klasör; `_macros.html`, `_shop_macros.html` ortak parçalar |
| `app/services/` | İş | İş kuralları |
| `app/ai/` | İş | `trend.py` (yapay zekâsız analiz), `llm_advisor.py` (istem, çağrı, doğrulama) |
| `app/integrations/` | Entegrasyon | Ortak HTTP katmanı, fiyat ve ödeme istemcileri (gerçek + sahte) |
| `app/repositories/` | Veri | Sorgular |
| `app/models/` | Veri | Tablolar ve ilişkiler |
| `migrations_flask/` | Veri | Alembic migration'ları (`flask db upgrade`) |
| `config.py` | — | Ortam ayarları; gizli değerler yalnızca ortam değişkeninden |
| `scripts/` | — | Başlangıç ve demo verisi, ER diyagramı üretici |
| `tests/` | — | 300+ otomatik test (birim + entegrasyon) |
| `docs/` | — | Teknik belgeler ve haftalık raporlar |
| `run.py`, `gunicorn.conf.py`, `render.yaml` | — | Yerel çalıştırma, canlı sunucu ayarı, Render tanımı |
| `masaustu.py`, `build_exe.py` | — | Masaüstü (.exe) sürümü |
| `migrations/`, `src/` | — | Hafta 4 Node.js + SQLite alıştırması (uygulama kullanmaz) |

## 5. Bir isteğin yolculuğu

**Örnek 1: Üretici ürün ekler** (`POST /uretici/urunler/yeni`)
1. `producer_routes.new_product`: `@role_required(PRODUCER)` rolü, Flask-WTF CSRF anahtarını kontrol eder.
2. `ProductForm` alanları doğrular (zorunlu alan, stok ≥ 0, görsel uzantısı ve 5 MB sınırı).
3. `producer_service.create_product` iş kurallarını uygular (kategori var mı, birim geçerli mi, dosya gerçekten resim mi);
   fotoğraf `product_images` tablosuna yazılır.
4. Repository kaydı ekler ve **tek işlemde** commit eder; hata olursa fotoğraf da geri alınır.
5. Veritabanı kısıtları (FK, NOT NULL, CHECK) son savunma hattıdır.

**Örnek 2: Müşteri öder** (`POST /siparislerim/<id>/odeme`)
1. Rota siparişin bu müşteriye ait olduğunu kontrol eder (değilse 404).
2. `PaymentForm`: Luhn ve son kullanma kontrolü; hatalı kart dış servise hiç gitmez.
3. `payment_service.pay_order`: ödeme kaydı `INITIATED` olarak yazılır → `integrations/payment_api` (zaman aşımı,
   `Idempotency-Key`) → başarılıysa sipariş `PAID` olur ve **aynı işlemde** üreticiye bildirim kaydedilir.
4. Ret veya zaman aşımında ödeme `FAILED`; sipariş "ödeme bekleniyor"da kalır, kullanıcı nedenini görür.

## 6. Ortamlar

| | Yerel | Canlı | Masaüstü |
|---|---|---|---|
| Ayar sınıfı | `DevelopmentConfig` | `ProductionConfig` | `ProductionConfig` (HTTP çerezine izinli) |
| Veritabanı | SQLite `instance/app.db` | PostgreSQL (Neon) | SQLite `%LOCALAPPDATA%\TarladanSofraya\veri.db` |
| Web sunucusu | `python run.py` (Flask) | gunicorn (`gunicorn.conf.py`) | waitress |
| Gizli değerler | `.env` dosyası | Render ortam değişkenleri | ilk açılışta rastgele üretilir |
| Dış servisler | sahte (varsayılan) | sahte ödeme ve fiyat, Gemini | sahte |

Testler `TestingConfig` ile bellekte SQLite kullanır; internete çıkmaz, anahtar istemez.

## 7. Sözlü sınav: "Katmanlı mimariyi neden tercih ettin?"

Her katmanın tek bir görevi olsun diye. Arayüz, iş kuralları ve veri erişimi ayrı olunca bir yerdeki değişiklik
diğerini bozmuyor. Örneğin veritabanını SQLite'tan PostgreSQL'e, sonra Render'dan Neon'a taşıdım; rotalarda hiçbir şey
değişmedi. İş kuralları servislerde olduğu için testleri HTTP olmadan yazabildim. Güvenlik kontrolü yalnızca arayüze
bırakılmıyor.

## 8. Hafta 3 sözlü sınavının diğer soruları

**2) İlişki türlerini örnekle açıkla.** (Tümü [`ER_DIYAGRAMI.md`](ER_DIYAGRAMI.md)'de)

| Tür | Örnek | Nasıl kuruldu |
|---|---|---|
| 1-1 | Kullanıcı ↔ üretici profili; kullanıcı ↔ sepet; sipariş ↔ ödeme; sipariş kalemi ↔ değerlendirme | Yabancı anahtar + `UNIQUE` (`producer_profiles.user_id` tekil) |
| 1-N | Üretici → ürünler; ürün → ilanlar; sipariş → kalemler; kategori → alt kategoriler (kendine bağlı) | Çok tarafta yabancı anahtar (`products.producer_id`) |
| N-N | Sipariş ↔ ilan (bir siparişte çok ilan, bir ilan çok siparişte); sepet ↔ ilan | Ara tablo: `order_items` (miktar ve o anki fiyatı da tutar), `cart_items` (`cart_id + listing_id` tekil) |

**3) Hangi varlıklar birincil anahtar taşıyor, neden?** Her tablo: `id` (otomatik artan tam sayı, `BaseModel`'de).
Anlamı olmayan, değişmeyen bir anahtar; e-posta veya ürün adı değişebilir, bu yüzden anahtar yapılmadı. Bunlar ayrıca
`UNIQUE` kısıtıyla tekil tutulur (`users.email`, `categories.slug`). Ara tablolarda da `id` var; tekrarı
`UNIQUE (cart_id, listing_id)` önler.

**4) Klasör yapısını hangi mantıkla kurdun?** Katmana göre: `routes/`, `services/`, `repositories/`, `models/`,
`templates/`; dış servisler `integrations/`, yapay zekâ `ai/`. Bir dosyanın nerede olduğu, ne iş yaptığından
bellidir (4. bölüm). Testler `tests/`, belgeler `docs/`, migration'lar `migrations_flask/`.

**5) `.gitignore` neden gereklidir, neler eklenmemeli?** Git'e girmemesi gereken dosyaları dışarıda tutar:
gizli bilgiler (`.env`: parola, API anahtarı), yerel veri tabanı (`instance/`, `*.db`; içinde kullanıcı verisi olabilir),
yeniden üretilebilen dosyalar (`venv/`, `__pycache__/`, `.coverage`), kullanıcı yüklemeleri. Bir kez git'e giren
dosya `.gitignore`'a sonradan eklense de geçmişte kalır; bu yüzden gizli bilgi baştan dışarıda tutulmalı
(Hafta 14'te git geçmişi tarandı, sızıntı yok).

