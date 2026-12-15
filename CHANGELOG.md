# Değişiklik Günlüğü (CHANGELOG)

Bu dosya [Keep a Changelog](https://keepachangelog.com/tr/1.1.0/) düzenine, sürüm numaraları
[Semantic Versioning](https://semver.org/lang/tr/) kuralına (MAJOR.MINOR.PATCH) uyar.
Her sürüm bir Git etiketiyle (`git tag -a vX.Y.Z`) işaretlenir.

## [Yayımlanmadı]

## [1.0.1] - 2026-12-16
### Güvenlik
- Her yanıta tarayıcı güvenlik başlıkları: `Content-Security-Policy`, `X-Frame-Options: DENY`,
  `X-Content-Type-Options: nosniff`, `Referrer-Policy` (OWASP A05; ayrıntı `docs/GUVENLIK_NOTU.md` 4.2)
- CSP satır içi JavaScript'i yasakladığı için silme/iptal onayları `onsubmit` yerine `data-onay` + `static/js/app.js`;
  413 sayfasındaki `javascript:history.back()` normal bağlantı oldu
- `tests/test_security_headers.py`: başlıklar ve şablonlarda satır içi JavaScript olmaması; testler: toplam 324

### Belgeler
- Ders planıyla son karşılaştırmada bulunan eksikler: `GUVENLIK_NOTU.md`'ye OWASP Top 10 karşılaştırması (Hafta 5),
  `MIMARI.md`'ye Hafta 3 sözlü sorularının 2-5'i (ilişki türleri, birincil anahtar, klasör yapısı, `.gitignore`)

## [1.0.0] - 2026-12-16 — Hafta 15: Final Entegrasyon ve Savunma Hazırlığı
İlk kararlı (final) sürüm. Bu hafta yeni özellik eklenmedi (kod dondurma); yalnızca doğrulama ve belge.
### Eklendi
- `tests/test_final_e2e.py`: tüm modüller (kategori, ürün+fotoğraf, ilan, hal fiyatı, fiyat önerisi, sepet,
  sipariş, ödeme, bildirim, değerlendirme, itibar, rapor+CSV, moderasyon, yönetici paneli) tek senaryoda
- `scripts/canli_kontrol.py`: savunmadan önce canlı sitenin sayfalarını ve sürümünü kontrol eder
- `docs/HAFTA15_FINAL_SAVUNMA.md`: modüllerin bağlantısı, mimari kararların artı/eksileri, yapay zekâ kullanımı,
  ölçeklendirme, sunum taslağı, olası jüri soruları, bilinen sınırlamalar, savunma kontrol listesi

### Değişti
- `docs/DEMO_SENARYOSU.md`: vize demosu yerine final demo (~10 dk, tüm modüller); canlıda demo ilanının
  her açılışta kaldırıldığı hesaba katıldı
- Testler: toplam 320

## [0.14.0] - 2026-12-15 — Hafta 14: Dokümantasyon, Arayüz İyileştirme ve Dağıtım Hazırlığı
### Eklendi
- README sıfırdan: role göre özellikler, Windows/macOS/Linux kurulumu, 16 ortam değişkeni, tüm komutlar, sorun giderme
- `docs/API.md` (53 adres, CLI komutları, dış servisler); `docs/HAFTA14_DOKUMANTASYON_DAGITIM.md`
- `scripts/er_diyagrami.py`: ER diyagramı modellerden üretilir
- `tests/test_docs.py`: belgeler koda göre denetlenir (ortam değişkenleri, komutlar, adresler, ER, bağlantılar, `.env.example`'da gizli bilgi)
- `tests/test_accessibility.py`: 28 sayfada temel erişilebilirlik denetimi
- Arayüz: "İçeriğe geç" bağlantısı, menüde bulunulan sayfa işaretli (`aria-current`), belirgin klavye odağı,
  uzun işlemlerde (ödeme, sipariş, fiyat önerisi, hal fiyatı güncelleme) düğme kilitlenir ve "…yapılıyor" yazar

### Değişti
- `docs/MIMARI.md`, `docs/CANLI_YAYIN.md` (Render + Neon), `docs/ER_DIYAGRAMI.md` (16 tablo) güncel koda göre yeniden yazıldı
- Hafta 4 Node.js bölümü README'den `docs/HAFTA4_VERITABANI.md`'ye taşındı; eski `docs/er_diyagrami.png` kaldırıldı
- `.env.example`: `AI_ENABLED` eklendi, `DATABASE_URL` açıklaması Neon'a göre
- `requirements.txt`: `WTForms<3.4` (temiz kurulum denemesinde 3.4'te kaldırılacak biçim uyarısı çıktı)

### Düzeltildi
- Arama kutuları ve profildeki e-posta alanı etiketsizdi (ekran okuyucu); ilan kartlarında her ilana çift bağlantı
- ER belgesinde olmayan sütunlar ve "kartın son 4 hanesi saklanır" yanlışı; belgedeki kişisel klasör yolu
- Testler: toplam 317

## [0.13.1] - 2026-12-14
### Düzeltildi
- H-18: Yöneticinin "Fiyatları güncelle" hız sınırı, sunucu 60 sn'den yeni açıldıysa ilk basışı da reddediyordu
  (`time.monotonic()` açılıştan beri geçen süre; "son çalışma" 0 ile başlıyordu). GitHub'da testleri kararsız yapıyordu
- CI: başarısız testler GitHub'da not (annotation) olarak görünür; eylemler Node.js 24 sürümlerinde
- Testler: toplam 302

## [0.13.0] - 2026-12-14 — Hafta 13: Test ve Hata Ayıklama
### Eklendi
- `tests/test_unit_rules.py`: kritik iş kuralları için 49 birim ve sınır durumu testi (sipariş durum
  makinesi, ilan/sepet doğrulaması, stok yarışında tam geri alma, değerlendirme eşikleri, giriş kilidi)
- `tests/test_regressions.py`: H-05, H-07, H-10 hataları için regresyon testleri
- Test piramidi: testler otomatik "unit" / "integration" etiketlenir (`pytest -m unit`); `pytest.ini`
- GitHub Actions: her push'ta testler ve kapsam raporu (`.github/workflows/testler.yml`), README'de rozet
- `pytest-cov`; kapsam %93 → %94 (ilan servisi %80 → %98, sipariş servisi %100)
- Belge: `docs/HAFTA13_TEST_HATA_AYIKLAMA.md` (test raporu, 17 düzeltilmiş hata, bilinen hatalar, adım adım ayıklama)

### Düzeltildi
- Testler arasında açık kalan veritabanı bağlantıları (`conftest.py`: `db.engine.dispose()`); uyarı 128 → 4
- Testler: toplam 301

## [0.12.1] - 2026-11-27
### Düzeltildi
- Bildirimlerde tutar ve miktar Türkçe biçimde: "180,00 TL" (önceden "180.00 TL"), "4,5 kg"

## [0.12.0] - 2026-11-27 — Hafta 12: Satış Raporu ve Bildirimler
### Eklendi
- Satış raporu: üretici `/uretici/rapor`, yönetici `/yonetici/rapor` (son 7/30/90 gün). Ciro (yalnızca
  ödendi/kargoda/teslim), sipariş sayısı, ortalama sipariş, iptal oranı, birime göre miktar, en çok satanlar,
  önceki döneme göre değişim, otomatik özet metni; yönetici için üreticiye göre ciro
- Günlük ciro grafiği (SVG, 0'dan başlayan eksen, Türkiye günü, boş gün = 0)
- CSV dışa aktarma (Excel uyumlu: BOM, `;`, ondalık virgül; formül enjeksiyonu önlemi)
- Bildirimler: sipariş ödendi/kargoda/teslim/iptal, stok eşiği ve tükenme (yalnızca ilk geçişte), yeni
  değerlendirme. Menüde 🔔 ve okunmamış sayısı, `/bildirimler`. Olayla aynı işlemde kaydedilir
- `notifications` tablosu (migration `c4e7a19d3b60`); `tr_time` şablon filtresi (Türkiye saati)
- Testler: `tests/test_reports.py` (19 test; toplam 249)
- Belge: `docs/HAFTA12_RAPOR_BILDIRIM.md`

## [0.11.0] - 2026-11-27 — Hafta 11: Değerlendirme ve İtibar Modülü
### Eklendi
- Müşteri teslim edilmiş siparişteki her ürünü 1-5 yıldız ve yorumla değerlendirir (sipariş detayı)
- İş kuralları: yalnızca siparişin sahibi, yalnızca teslimden sonra ve 30 gün içinde, kalem başına tek yorum,
  1-2 yıldızda gerekçe zorunlu (`app/services/review_service.py`)
- Kötüye kullanım önleme: doğrulanmış satın alma, her müşteri tek oy, Bayes ortalaması, günlük sınır,
  bağlantı/telefon/e-posta/spam denetimi, yönetici moderasyonu (`/yonetici/degerlendirmeler`)
- İtibar: Bayes ortalaması, üretici profilinde önbellek; `flask recompute-reputation`
- İlan sayfasında ürün puanı ve "Satın aldı" etiketli yorumlar; ilan kartında üretici puanı
- Üretici: `/uretici/degerlendirmeler`; panelde itibar kartı bağlantılı
- Testler: `tests/test_reviews.py` (39 test; toplam 230)
- Belge: `docs/HAFTA11_DEGERLENDIRME_ITIBAR.md`

## [0.10.8] - 2026-11-27
### Değişti
- Canlı veri tabanı Render'dan **Neon**'a (neon.tech, ücretsiz, süresi dolmaz) taşındı. Render'ın ücretsiz
  PostgreSQL'i 1 Aralık 2026'da silinecekti. Tüm tablolar kopyalandı, satır sayıları ve fotoğrafların
  içeriği birebir doğrulandı. `render.yaml`: Render veri tabanı kaldırıldı, `DATABASE_URL` panelden girilir

## [0.10.7] - 2026-11-27
### Düzeltildi
- Yapay zekânın gerekçeleri "Yeniden hesapla" sonrası görünmüyordu (kayıtlı öneride gerekçe alanı yoktu).
  `price_predictions.reasons` sütunu eklendi (migration `b81c4e2d9a57`)
- Testler: toplam 191

## [0.10.6] - 2026-11-27
### Düzeltildi
- Canlıda Gemini fiyat önerisi zaman aşımına uğruyordu (`gemini-3.8-flash` 30 sn içinde yanıt vermedi,
  tekrar deneme de aşıldı; kural tabanlı öneriye düşülüyordu). Varsayılan model `gemini-3.5-flash-lite`
  (en hızlı ücretsiz model), düşünme `minimal`, tek deneme ve 60 sn zaman aşımı
- AI günlüğünde her çağrının süresi (sn) görünüyor

## [0.10.5] - 2026-11-27
### Kaldırıldı
- Yapay zekâ fotoğraf incelemesi (0.10.4'te eklenmişti) isteğe göre kaldırıldı: sayfa, 📷 düğmesi,
  `app/ai/photo_review.py`, testleri. Fotoğrafların veri tabanında saklanması kalıyor
- Testler: toplam 190

## [0.10.4] - 2026-11-27
### Eklendi
- **Fotoğraf incelemesi:** yapay zekâ (Gemini veya Claude) ürün fotoğrafına bakar; fotoğrafın ürünü
  gösterip göstermediğini, görünen tazeliği, fotoğraf kalitesini (1-5) ve ilan için önerileri verir.
  `/uretici/urunler/<id>/fotograf-incelemesi` (Ürünlerim → 📷). Çıktı `validate_photo_output` ile doğrulanır;
  kural tabanlı yedek yok, sorun olursa nedeni gösterilir. Günde ürün başına en fazla 5 inceleme
- Testler: fotoğraf incelemesi ve fotoğraf saklama (toplam 204)

### Değişti
- Ürün fotoğrafları diskte değil **veri tabanında** (`product_images` tablosu, migration `a7d3e9f1b204`).
  Render'ın ücretsiz planında disk geçici olduğu için yüklenen fotoğraflar her güncellemede ve uyandırmada
  siliniyordu. Fotoğraf `/urun-resmi/<id>` adresinden sunulur
- Eski sürümde diske yüklenmiş ama silinmiş fotoğraflar için kırık resim yerine yer tutucu gösterilir

### Düzeltildi
- `migrations_flask/env.py`: yerel SQLite'ta `flask db upgrade` son migration'ları kaydetmiyordu
  (PRAGMA komutu SQLAlchemy 2'de işlem başlatıyor, Alembic commit etmiyordu). PostgreSQL etkilenmiyordu

## [0.10.3] - 2026-11-26
### Düzeltildi
- Canlıda öneri sayfası 503 veriyordu: gunicorn isteği 30 sn'de kesiyordu, yapay zekâ çağrısı
  (30 sn zaman aşımı + bir yeniden deneme) bundan uzun sürebiliyordu. `gunicorn.conf.py`: `timeout = 120`
- Gemini yanıtı kural tabanlıya düşüyordu: Gemini 3'ün "düşünme" adımı `maxOutputTokens`'tan düşüyor,
  cevap yarıda kalabiliyordu. `thinkingConfig.thinkingLevel = "low"`, `maxOutputTokens` 8192;
  model bu ayarı reddederse (400) ayarsız tekrar denenir
- Yapay zekâ çıktısı kullanılmadığında nedeni Render günlüğüne (Logs) de yazılıyor

## [0.10.2] - 2026-11-26
### Eklendi
- Ücretsiz yapay zekâ seçeneği: Google Gemini (ücretsiz katman). `.env` içine yalnızca
  `GEMINI_API_KEY` yazılırsa öneriler Gemini ile üretilir; ek paket gerekmez (Hafta 9'daki HTTP katmanı kullanılır)
- Ayarlar: `GEMINI_API_KEY`, `AI_PROVIDER` (gemini / anthropic); `AI_MODEL` sağlayıcıya göre varsayılan alır
- Gemini şemayı reddederse (HTTP 400) şemasız bir kez daha denenir; hız sınırı (429) ve kesik/boş yanıt kural tabanlı öneriye düşer
- Testler: Gemini yolu için 7 test (gerçek API çağrılmaz)

### Değişti
- Öneri sayfasında hangi modelin kullanıldığı yazıyor (önceden sabit "Claude")
- Belgeler: Hafta 9'a örnek istek/yanıt bölümü (fiyat, hız sınırı, ödeme, Gemini); Hafta 10 belgesi iki sağlayıcıya göre güncellendi; test sayısı 189

## [0.10.1] - 2026-11-18
### Eklendi
- `flask remove-demo-listings`: demo üreticilerin ilanlarını Pazar'dan kaldırır (siparişi olan kapatılır);
  Render açılış komutunda çalışır. Demo hesaplar ve ürünler kalır
- Test: `test_remove_demo_listings` (toplam 182)
- Belge: gerçek hal fiyatı kaynağı araştırması (`docs/HAFTA9_API_ENTEGRASYONU.md`); AI kullanım günlüğü Hafta 9-10 notları

## [0.10.0] - 2026-11-18 — Hafta 10: Yapay zekâ bileşeni
### Eklendi
- Fiyat trendi ve satış zamanı önerisi: `/uretici/urunler/<id>/fiyat-onerisi` (Ürünlerim → 📈 düğmesi)
- `app/ai/trend.py`: fiyat serisi analizi (doğrusal regresyon, R², oynaklık, 7 günlük tahmin) ve kural tabanlı öneri
- `app/ai/llm_advisor.py`: istem tasarımı, Anthropic Claude çağrısı (JSON şemalı yapılandırılmış çıktı), çıktı doğrulama
- `app/services/ai_service.py`: hatalı/boş çıktıda kural tabanlı öneriye geçiş, günlük önbellek, günde 5 yenileme sınırı
- AI günlüğü: `instance/ai_gunlugu.jsonl` ve yönetici sayfası `/yonetici/ai-gunlugu`
- `price_predictions` tablosu artık dolduruluyor
- Ayarlar: `ANTHROPIC_API_KEY`, `AI_MODEL` (anahtar yoksa bileşen kapalı, uygulama çalışır)
- Paket: `anthropic` (resmi Python SDK'sı)
- Testler: `tests/test_ai.py` (45 test; toplam 181)
- Belge: `docs/HAFTA10_YAPAY_ZEKA.md`

## [0.9.0] - 2026-11-18 — Hafta 9: Harici API entegrasyonu
### Eklendi
- Ortak HTTP katmanı `app/integrations/http.py`: zaman aşımı, yeniden deneme, 429 `Retry-After`, 7 hata sınıfı
- Hal fiyatı istemcisi (gerçek + sahte), yanıt doğrulama; `flask fetch-prices --days N`
- Herkese açık `/hal-fiyatlari` sayfası; yönetici "Fiyatları güncelle" düğmesi (dakikada bir)
- Ödeme istemcisi (gerçek + test modu): HMAC imza, `Idempotency-Key`, test kartları
- Ödeme formu `/siparislerim/<id>/odeme` (Luhn ve son kullanma kontrolü; kart bilgisi saklanmaz)
- Ödenmiş siparişin iptalinde sağlayıcıdan iade; iade başarısızsa sipariş iptal edilmez
- Ayarlar: `USE_MOCK_APIS`, `PRICE_API_*`, `PAYMENT_API_*` (yalnızca ortam değişkeni)
- Testler: `tests/test_api_integration.py` (38 test)
- Belge: `docs/HAFTA9_API_ENTEGRASYONU.md`

### Değişti
- Sipariş artık durum düğmesiyle "ödendi" yapılamaz; yalnızca ödeme formuyla (sahte `_mock_payment` kaldırıldı)
- Başarısız ödemede sipariş "ödeme bekleniyor" durumunda kalır, tekrar denenebilir
- `render.yaml`: açılışta `flask fetch-prices --days 60`; `USE_MOCK_APIS`, `ANTHROPIC_API_KEY` değişkenleri
- Masaüstü sürümü açılışta örnek hal fiyatlarını yükler

## [0.8.3] - 2026-11-01
### Değişti
- Kapya biber fotoğrafı düzeltildi (yeşil biber yerine kırmızı kapya biber)

## [0.8.2] - 2026-11-01
### Değişti
- Demo ürün görselleri çizimden gerçek fotoğraflara çevrildi (`.jpg`, 4:3). Kaynak notu: `app/static/img/demo/KAYNAK.md`
- `flask seed-demo` eski demo görselini (`.png`) yenisiyle değiştirir; üreticinin kendi yüklediği görsele dokunmaz

## [0.8.1] - 2026-11-01
### Eklendi
- Demo ürünlerine örnek görseller (`app/static/img/demo/`, projede çizilmiş illüstrasyonlar). Canlıda görselsiz eklenmiş demo ürünlerine `flask seed-demo` görseli sonradan ekler.
- Test: `test_demo_products_have_sample_images` (toplam 98 test)

## [0.8.0] - 2026-11-01 — Vize ara sürümü
Kullanıcı + veri tabanı + çekirdek modüller (ürün, ilan, sepet, sipariş) uçtan uca çalışır.

### Eklendi
- Uçtan uca entegrasyon testleri, duman (smoke) testi ve regresyon testleri (`tests/test_integration.py`, 10 test; toplam 97)
- Yönetici paneli özeti: kullanıcı (role göre), ürün, açık ilan, sipariş (duruma göre), ciro
- Yönetici sipariş takibi: `/yonetici/siparisler` (durum filtresi) ve `/yonetici/siparisler/<id>`
- Sürüm numarası (`app/__init__.py` → `__version__`) ve sayfanın alt bilgisinde gösterimi
- `flask seed-demo` demo yöneticisi de ekler (`yonetici@example.com`, parola `DEMO_PASSWORD`)
- Belgeler: `docs/HAFTA8_ARA_SURUM.md`, `DEMO_SENARYOSU.md`, `AI_KULLANIM_GUNLUGU.md`, `ILERLEME_RAPORU.md`, `SOZLU_HAFTA8.md`

### Düzeltildi
- SQLite'ta yabancı anahtar denetimi kapalıydı; artık her bağlantıda `PRAGMA foreign_keys = ON` (yerel ve canlı aynı davranır)
- Bir müşterinin sepetindeki ilana sahip ürün silinince oluşan 500 hatası (`IntegrityError`)
- İlanı olan ürünün biriminin (kg → adet) değiştirilebilmesi
- Yöneticinin sipariş durumunu değiştirdikten sonra genel panele atılması

### Değişti
- `/yonetici/panel` rotası `main_routes.py`'den `admin_routes.py`'ye taşındı (adres aynı)
- Migration sırasında SQLite yabancı anahtar denetimi geçici kapatılır (`migrations_flask/env.py`)

## [0.7.0] - 2026-11-01 — Hafta 7 (etiketsiz)
İlan, sepet, sipariş yaşam döngüsü (durum makinesi), mock ödeme, Render canlı yayın.

## [0.6.0] - Hafta 6 (etiketsiz)
Üretici profili, ürün CRUD, görsel yükleme, hızlı stok güncelleme, yönetici kategori yönetimi.

## [0.5.0] - Hafta 5 (etiketsiz)
Kayıt/giriş, rol tabanlı yetkilendirme, CSRF, hatalı giriş sınırı.

## [0.3.0 - 0.4.0] - Hafta 3-4 (etiketsiz)
Proje iskeleti, katmanlı mimari, ER modeli; Node.js + SQLite veri tabanı alıştırması.

> 0.8.0 öncesi sürümler geriye dönük yazılmıştır; o haftalarda Git etiketi atılmamıştı
> ("ara sürümü etiketlememek" hatası). 0.8.0 ilk etiketli sürümdür.
