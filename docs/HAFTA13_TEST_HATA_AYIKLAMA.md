# Hafta 13 — Test ve Hata Ayıklama

**Amaç:** Temel birim ve entegrasyon testleri yazmak, hataları ayıklamak ve kararlılığı artırmak.
**Sürüm:** `v0.13.1` · **Sonuç:** 302 test, hepsi geçiyor · kapsam %94

## 1. Teslim edilenler

| Çıktı | Nerede |
|---|---|
| Test dosyaları | `tests/` (14 dosya). Bu hafta eklenenler: `test_unit_rules.py` (49 birim/sınır testi), `test_regressions.py` (4 regresyon testi) |
| Test sonuç raporu | Bu belgenin 2. ve 3. bölümleri; GitHub'da her push'ta **Actions → Testler** |
| Düzeltilen hata listesi | Bu belgenin 6. bölümü (18 hata, her birinin testi) |
| Bilinen hatalar | Bu belgenin 7. bölümü |
| Otomatik test (CI) | `.github/workflows/testler.yml` |

## 2. Test sonuç raporu

```
> python -m pytest --cov=app
301 passed, 4 warnings in 168.19s
TOTAL   3200 satır   197 çalışmayan   %94 kapsam
```

| Komut | Ne çalışır |
|---|---|
| `python -m pytest` | Tüm testler (302) |
| `python -m pytest -m unit` | Yalnızca birim testleri (128, hızlı) |
| `python -m pytest -m integration` | Yalnızca entegrasyon testleri (174) |
| `python -m pytest --cov=app --cov-report=term-missing` | Kapsam raporu; hangi satırların hiç çalışmadığını gösterir |

**Test piramidi:** Her test, `tests/conftest.py`'de otomatik etiketlenir. HTTP istemcisi (`client`) kullanan test **entegrasyon**, kullanmayan **birim** sayılır.

| Dosya | Birim | Entegrasyon | Ne test ediliyor |
|---|---:|---:|---|
| `test_unit_rules.py` | 49 | – | **Hafta 13:** kritik iş kuralları ve sınır durumları (servis katmanı) |
| `test_regressions.py` | 4 | – | **Hafta 13:** düzeltilmiş hatalar geri gelmesin |
| `test_auth.py` | – | 19 | Kayıt, giriş, rol, hatalı giriş kilidi, açık yönlendirme (Hafta 5) |
| `test_models.py` | 3 | – | Model kısıtları |
| `test_categories.py` | 1 | 8 | Kategori yönetimi (Hafta 6) |
| `test_producer.py` | – | 25 | Ürün, fotoğraf, sahiplik (Hafta 6) |
| `test_shop.py` | – | 32 | İlan, sepet, sipariş, durum makinesi (Hafta 7) |
| `test_integration.py` | 1 | 11 | **Uçtan uca senaryo**, duman testi, Hafta 8 regresyonları |
| `test_api_integration.py` | 24 | 14 | HTTP katmanı, fiyat ve ödeme API'si (Hafta 9) |
| `test_ai.py` | 28 | 25 | Trend, yapay zekâ doğrulaması, Gemini/Claude (Hafta 10) |
| `test_reviews.py` | 16 | 23 | Değerlendirme ve itibar (Hafta 11) |
| `test_reports.py` | 2 | 17 | Rapor ve bildirimler (Hafta 12) |
| **Toplam** | **128** | **174** | **302** |

**Dış servisler:** Testler internete çıkmaz, para harcamaz, anahtar istemez. Ödeme, hal fiyatı ve yapay zekâ için sahte servisler (`TestingConfig`) ve sahte istemciler (monkeypatch) kullanılır. Bu yüzden GitHub'da da anahtarsız çalışır.

## 3. Test kapsamı (coverage)

Kapsam ölçümü bu hafta **gerçek bir boşluk buldu**. Formlar hatalı girdiyi servise ulaşmadan durdurduğu için, entegrasyon testleri servis katmanındaki kontrolleri hiç çalıştırmıyordu. Oysa projenin kuralı "form atlanabilir, servis tekrar kontrol eder". `test_unit_rules.py` bu kontrolleri doğrudan dener.

| Modül | Hafta 12 | Hafta 13 |
|---|---:|---:|
| `listing_service` (ilan kuralları) | %80 | **%98** |
| `cart_service` (sepet kuralları) | %90 | **%96** |
| `order_service` (sipariş, stok, durum makinesi) | %94 | **%100** |
| **Tüm uygulama** | **%93** | **%94** |

**Neden %100 hedeflenmez?**
- **Yüzde, kalitenin ölçüsü değil.** %100 kapsam "her satır en az bir kez çalıştı" demektir, "doğru sonucu verdi" demek değildir. Assert'i olmayan bir test de kapsamı artırır.
- **Kalan satırların çoğu düşük riskli:** CLI komutlarının çıktı satırları, canlıya özgü dallar (`ProductionConfig`'te SECRET_KEY kontrolü, ProxyFix), tarayıcıda zaten görünen 404 dalları.
- **Son %5-6 pahalı:** Gerçek Anthropic SDK hata türlerini, gerçek ağ kesintilerini taklit etmek çok emek ister ve test kodunu kırılgan yapar.
- **Önce kritik akışlar:** Kapsam, test edilmemiş kritik yerleri bulmak için kullanıldı, hedef olarak değil. Ödeme, stok ve sipariş durumu gibi kritik akışlarda kapsam %95-100.

## 4. Kritik akışlar ve test edilen senaryolar

| Akış | Neden kritik | Testler |
|---|---|---|
| Sipariş durum makinesi | Yanlış geçiş: ödenmeden kargo, teslimden sonra iptal | `test_transition_table` (8 geçiş × rol), `test_terminal_states_*`, `test_unrelated_user_*` |
| Sepetten siparişe (stok) | Para ve stok tutarlılığı | `test_checkout_race_condition_rolls_everything_back`, `test_checkout_freezes_price_*` |
| Ödeme ve iade | Para | `test_api_integration.py` (reddedilen kart, zaman aşımı, iade başarısızsa iptal yok) |
| Yetki ve sahiplik | Başkasının verisi | Her modülde 403/404 testleri; açık yönlendirme testleri |
| Yapay zekâ çıktısı | Hatalı veya saçma öneri | `test_invalid_output_rejected` (9 kural), kural tabanlı öneriye düşme testleri |
| Uçtan uca | Modüller birlikte | `test_end_to_end_happy_path`: kayıt → ürün → ilan → sepet → sipariş → ödeme → kargo → teslim |

**Yalnızca mutlu yol test edilmiyor.** Testlerin çoğu bir şeyin **olmaması** gerektiğini dener: reddedilen kart, stok yarışı, süresi geçmiş yorum, başkasının siparişi, bozuk JSON, zaman aşımı, 429.

## 5. Sınır durumu (edge case) örnekleri

Hatalar en çok kuralın tam eşiğinde çıkar. Bu yüzden eşiğin iki yanı ayrı ayrı test edilir:

| Kural | Reddedilen | Kabul edilen | Test |
|---|---|---|---|
| Teslimat adresi en az 10 karakter | 9 karakter; `"   12345678   "` (boşluk sayılmaz) | tam 10 | `test_checkout_address_boundary` |
| En az sipariş 2 kg, stok 40 kg | 1,99 ve 40,01 | 2 ve 40 | `test_add_to_cart_quantity_boundaries` |
| Değerlendirme teslimden 30 gün içinde | 30 gün + 1 saniye | 30 gün − 1 dakika | `test_review_window_*` |
| 1-2★'da en az 15 karakter gerekçe | 14 karakter | 15 karakter | `test_low_rating_comment_length_boundary` |
| Puan 1-5 | 0, 6, `True`, `"abc"` | 1 ve 5 | `test_rating_extremes_accepted`, `test_invalid_rating_rejected` |
| 5 hatalı girişte 5 dakika kilit | — | 4. hatada kilit yok; 299. sn kilitli, 300. sn açık | `test_login_limiter_threshold_and_expiry` (sahte saat) |
| İlan bitiş tarihi | dün | bugün | `test_listing_end_date_*`, `test_listing_boundaries_accepted` |
| Depoda boşta 60 kg | 61 | 60 | `test_listing_validation_rejects`, `test_listing_boundaries_accepted` |
| "adet" birimi | 2,5 adet | 2 adet | `test_whole_number_units` |

## 6. Düzeltilen hata listesi

| No | Sürüm | Belirti | Kök neden | Düzeltme | Regresyon testi |
|---|---|---|---|---|---|
| H-01 | 0.8.0 | Yerelde hatalı silme geçiyor, canlıda 500 | SQLite yabancı anahtarı varsayılan olarak denetlemiyor | Her bağlantıda `PRAGMA foreign_keys=ON` | `test_regression_sqlite_foreign_keys_enforced` |
| H-02 | 0.8.0 | Sepette olan ürün silinince 500 | Bağımlı kayıt (sepet kalemi) önce silinmiyordu | Önce sepet kalemleri, sonra ürün | `test_regression_delete_product_that_is_in_a_cart` |
| H-03 | 0.8.0 | İlanı olan ürünün birimi kg → adet değişebiliyordu | Kontrol yoktu | İlanı varsa birim değişmez | `test_regression_unit_cannot_change_when_product_has_listings` |
| H-04 | 0.8.0 | Yönetici durum değiştirince panele atılıyordu | Yanlış yönlendirme | Siparişe geri döner | `test_regression_admin_status_change_returns_to_order` |
| H-05 | 0.10.3 | Canlıda öneri sayfası 503 | gunicorn isteği 30 sn'de kesiyordu, yapay zekâ çağrısı daha uzun sürebiliyordu | `gunicorn.conf.py`: `timeout = 120` | `test_h05_gunicorn_timeout_covers_ai_call` |
| H-06 | 0.10.3 | Gemini cevabı kural tabanlı öneriye düşüyordu | Düşünme token'ları `maxOutputTokens`'ı dolduruyordu | Düşünme seviyesi düşük, sınır yükseltildi | `test_gemini_output_is_used` |
| H-07 | 0.10.6 | "Yapay zekâ zamanında yanıt vermedi" (canlıda görüldü) | Yavaş model + zaman aşımında tekrar deneme (2 × 30 sn) | Hızlı model, tek deneme, 60 sn | `test_h07_gemini_timeout_is_not_retried` |
| H-08 | 0.10.7 | "Yeniden hesapla" sonrası gerekçeler kayboluyordu | Kayıtlı öneride gerekçe alanı yoktu | `price_predictions.reasons` sütunu | `test_ai_reasons_shown_after_refresh` |
| H-09 | 0.10.4 | Canlıda yüklenen fotoğraflar kayboluyordu | Render'ın ücretsiz diski geçici | Fotoğraflar veritabanında | `test_create_product_with_image`, `test_lost_old_disk_image_shows_placeholder` |
| H-10 | 0.10.4 | Yerelde `flask db upgrade` son migration'ları kaydetmiyordu | Bölüm 8'de adım adım | `env.py`: `connection.commit()` | `test_h10_sqlite_migrations_are_committed` |
| H-11 | 0.9.0 | Sipariş, ödeme alınmadan "ödendi" yapılabiliyordu | Durum düğmesi ödemeyi atlıyordu | Ödendi yalnızca ödeme servisiyle | `test_paid_status_cannot_be_set_without_payment` |
| H-12 | 0.10.0 | "Bal" ürünü "Balkabağı"yla eşleşebilirdi | Düz alt metin araması | Kelime başı eşleşmesi | `test_match_market_name_cases` |
| H-13 | 0.11.0 | E-postalı yorumda "bağlantı yasak" mesajı (yanlış neden) | Kontrollerin sırası | E-posta/telefon önce | `test_content_rules` |
| H-14 | 0.12.1 | Bildirimde "180.00 TL" (sitede "180,00 TL") | Python'un varsayılan sayı biçimi | Türkçe biçim | `test_order_lifecycle_notifications` |
| H-15 | 0.13.0 | Testlerde 128 uyarı (açık kalan veritabanı bağlantısı) | Test sonunda bağlantı havuzu kapatılmıyordu | `conftest.py`: `db.engine.dispose()` | Uyarı sayısı 128 → 4 |
| H-16 | 0.13.0 | Yeni birim testlerinde SQLAlchemy uyarıları | Test, nesneyi oturuma eklemeden sorgu çalıştırıyordu | Test yardımcıları düzeltildi | Uyarı yok |
| H-17 | 0.13.0 | Bir sınır testi yanlış kuralı deniyordu | `"aaaa…"` örneği "tekrar" kuralına takılıyordu, uzunluk kuralına değil | Gerçek cümle örneği | `test_low_rating_comment_length_boundary` |
| H-18 | 0.13.1 | GitHub'da testler bir kez başarısız, aynı kodla bir kez başarılı (**kararsız test**) | Yöneticinin "Fiyatları güncelle" hız sınırı "son çalışma" için 0 ile başlıyordu. `time.monotonic()` Linux'ta açılıştan beri geçen süre; makine 60 sn'den yeni açıldıysa ilk basış da reddediliyordu. (GitHub günlüğü giriş yapmadan okunamadığı için ilk başarısızlığın bu olduğu belirtilerden çıkarıldı.) | "Hiç çalışmadı" ayrı tutuluyor (`None`); CI'a hata notu eklentisi | `test_h18_first_manual_price_sync_allowed_right_after_boot` |

## 7. Bilinen hatalar ve sınırlamalar (açık)

| No | Durum | Etki | Neden şimdilik böyle |
|---|---|---|---|
| B-01 | Testlerde 4 `ResourceWarning` (rastgele testte) | Yok; testler geçiyor | Çöp toplayıcı zamanlamasına bağlı, kaynağı belirsiz; araştırmaya değer ama kritik değil |
| B-02 | Hal fiyatları örnek veri | Gerçek fiyat değil (ekranda belirtiliyor) | Ücretsiz, çalışan bir kaynak bulunamadı (Hafta 9 belgesi) |
| B-03 | Canlıda AI günlüğü site uyuyunca silinir | Eski kayıtlar görünmez | Render diski geçici; günlük dosyada tutuluyor |
| B-04 | Fotoğraf/AI günlük sınırları bellekte | Sunucu yeniden başlayınca sıfırlanır | Basitlik; kötüye kullanım riski düşük |
| B-05 | Masaüstü `.exe` eski sürüm | 9-12. hafta özellikleri yok | Derleme OneDrive kilidine takıldı; ders planında zorunlu değil |
| B-06 | En yeni paket sürümleriyle testlerde ~538 uyarı (bilgisayardaki sürümlerle 4) | Testler geçiyor | GitHub en yeni sürümleri kuruyor (`requirements.txt` aralık veriyor); Hafta 14'te incelendi: uyarılar WTForms 3.3'ten (3.4'te kaldırılacak `SelectField` biçimi). `WTForms<3.4` sabitlendi; uyarılar duruyor ama kırılma riski yok |

## 8. Bir hatayı adım adım ayıklama: H-10

1. **Belirti:** Yeni bir migration'ı denerken geçici bir SQLite dosyasında `flask db upgrade` çalıştırıldı. Ekranda "Running upgrade … product_images" yazdı, hata yoktu. Ama hemen ardından `flask db check` **"Target database is not up to date"** dedi.
2. **Yeniden üretme:** Aynı komutlar boş bir dosyada tekrarlandı: her seferinde aynı sonuç. Hata rastgele değildi.
3. **Veriye bakma:** Dosya doğrudan `sqlite3` ile açıldı. İlk migration'ın tabloları vardı, **`product_images` yoktu, `alembic_version` tablosu boştu**. Yani migration çalışmış ama son değişiklikler kaydedilmemişti.
4. **Hipotez:** "Kayıt (commit) yapılmıyor, bağlantı kapanınca geri alınıyor." İlk tabloların kalması şöyle açıklanıyordu: SQLite'ta `CREATE TABLE` kendiliğinden kaydediliyor, `INSERT` ise işlem içinde kalıyor.
5. **Kodu okuma:** `migrations_flask/env.py`. `context.begin_transaction()`'dan **önce** `connection.exec_driver_sql("PRAGMA foreign_keys=OFF")` çalışıyor (Hafta 8'de eklenmişti).
6. **Kök neden:** SQLAlchemy 2'de bir bağlantıda komut çalıştırınca işlem **kendiliğinden başlar** (autobegin). Alembic zaten açık bir işlem görünce onu dışarıdakinin yönettiğini varsayıyor ve **commit etmiyor**. Bağlantı kapanınca her şey geri alınıyor.
7. **Neden canlıda görülmedi?** PRAGMA yalnızca SQLite'ta çalışıyor; canlıdaki PostgreSQL'de bu satır hiç çalışmıyor. Hata yalnızca yerel geliştirmeyi etkiliyordu: README'deki `flask db upgrade` talimatı yarım kalıyordu.
8. **Düzeltme:** PRAGMA'dan sonra `connection.commit()`; kendiliğinden açılan işlem kapatılıyor, Alembic kendi işlemini açıp commit ediyor.
9. **Doğrulama:** Boş dosyada ve canlıdaki eski şemadan yükseltmede denendi; `flask db check` → "No new upgrade operations detected".
10. **Regresyon testi:** `test_h10_sqlite_migrations_are_committed` gerçek komutu ayrı bir süreçte çalıştırıp dosyaya bakıyor. **Testin işe yaradığı da kontrol edildi:** düzeltme geçici olarak geri alınınca test **başarısız oldu**, geri konunca geçti.

Ders: "Hata mesajı yok" ile "çalıştı" aynı şey değil; sonucu **veriye bakarak** doğrulamak gerekiyor.

## 9. Sözlü sınav soruları — cevaplarım

1. **Birim ve entegrasyon testi farkı nedir?** Birim testi tek bir fonksiyonu veya kuralı tek başına dener. Örneğin `compute_reputation` itibarı doğru hesaplıyor mu, sepet 40,01 kg'ı reddediyor mu? Hızlıdır ve başarısız olunca sorunun yeri bellidir. Entegrasyon testi parçaları birlikte dener: gerçek kullanıcı gibi form gönderilir, rota → servis → veritabanı → sayfa zinciri çalışır. Projede HTTP istemcisi kullanan testler entegrasyon (174), kullanmayanlar birim (127).
2. **Hangi senaryoları test ettin, neden?** Önce paranın, stoğun ve yetkinin söz konusu olduğu akışları: sipariş durum makinesi, sepetten siparişe, ödeme ve iade, sahiplik kontrolleri, yapay zekâ çıktısının doğrulanması. Ardından her hata için regresyon testi. Bölüm 4.
3. **Bir sınır durumu örnekle.** Teslimat adresi "en az 10 karakter": 9 karakter reddedilir, tam 10 kabul edilir. `"   12345678   "` 14 karakter görünse de boşluklar atıldığında 8 kalır ve reddedilir. Bölüm 5.
4. **Bulduğun bir hatayı nasıl ayıkladın?** H-10: belirti → yeniden üretme → veriye bakma → hipotez → kodu okuma → kök neden (SQLAlchemy 2 autobegin) → düzeltme → doğrulama → regresyon testi, ve testin hatayı yakaladığının kontrolü. Bölüm 8.
5. **Neden %100 kapsam hedeflenmez?** Kapsam "satır çalıştı" der, "doğru çalıştı" demez. Kalan satırlar çoğunlukla düşük riskli, son yüzdeler ise çok pahalı ve testleri kırılgan yapar. Kapsamı hedef olarak değil, test edilmemiş kritik yeri bulmak için kullandım: ilan servisi %80 → %98. Bölüm 3.

## 10. Haftalık kontrol kriterleri

- [x] Kritik akışlar test ediliyor (Bölüm 4; sipariş servisi %100)
- [x] Testler geçiyor (302/302; GitHub'da her push'ta otomatik)
- [x] Bilinen hatalar kayıtlı (Bölüm 6: 18 düzeltilmiş hata, her birinin testi; Bölüm 7: 6 açık hata ve sınırlama)
