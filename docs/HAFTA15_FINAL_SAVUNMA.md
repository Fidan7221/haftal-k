# Hafta 15 — Final Entegrasyon ve Savunma Hazırlığı

**Amaç:** Tüm sistemi son sürümde bütünleştirmek, uçtan uca doğrulamak ve final savunmasına hazırlanmak.
**Sürüm:** `v1.0.0` (final) · **Canlı:** https://tarladan-sofraya.onrender.com · **Sonuç:** 320 test, hepsi geçiyor

> **Bu belgenin bir kısmı taslaktır.** Ders planı, yapay zekânın olası jüri soruları ve sunum taslağı için
> kullanılmasına izin veriyor; sunumu, demoyu ve sistemin anlatımını ise öğrencinin kendisinin hazırlamasını istiyor.
> 4-8. bölümlerdeki cevaplar ve 9. bölümdeki sunum akışı **başlangıç noktasıdır**: kendi cümlelerimle yeniden
> yazmam, her iddiayı kodda bulup gösterebilmem gerekir. Ezberlenmiş cevap, ilk ek soruda belli olur.

## 1. Teslim edilenler

| Çıktı | Nerede |
|---|---|
| Final sürüm (etiketli) | Git etiketi `v1.0.0`; `CHANGELOG.md` → `[1.0.0]` |
| Final teknik dokümantasyon | [`README.md`](../README.md), [`MIMARI.md`](MIMARI.md), [`API.md`](API.md), [`ER_DIYAGRAMI.md`](ER_DIYAGRAMI.md), [`CANLI_YAYIN.md`](CANLI_YAYIN.md), haftalık belgeler |
| Uçtan uca doğrulama | `tests/test_final_e2e.py` (tüm modüller tek senaryoda), `scripts/canli_kontrol.py` (canlı site) |
| Sunum ve demo | [`DEMO_SENARYOSU.md`](DEMO_SENARYOSU.md) (final demo, ~10 dk), bu belgenin 9. bölümü (sunum taslağı) |

## 2. Final entegrasyon: modüller nasıl birbirine bağlı

Proje 15 haftada modül modül büyüdü. Final sürümde her modül, kendinden önce gelenin çıktısını kullanıyor:

| Modül (hafta) | Ne yapar | Neyi kullanır | Kim kullanır |
|---|---|---|---|
| Kullanıcı ve yetki (5) | Kayıt, giriş, roller, hatalı giriş kilidi | — | Tüm modüller (`@role_required`) |
| Kategori, ürün, fotoğraf (6) | Üreticinin deposu | Kullanıcı | İlan, fiyat önerisi |
| İlan, sepet, sipariş (7) | Satış; stok iki yerde düşer | Ürün | Ödeme, bildirim, rapor, değerlendirme |
| Yönetici paneli (8) | Platform özeti | Hepsi | Yönetici |
| Hal fiyatı ve ödeme API'si (9) | Dış servisler (zaman aşımı, yeniden deneme) | Sipariş | Fiyat önerisi, sipariş durumu |
| Yapay zekâ fiyat önerisi (10) | Trend + öneri, çıktıyı doğrular, yedek kural | Ürün, hal fiyatları | Üretici |
| Değerlendirme ve itibar (11) | Yalnızca teslim alınan ürüne yorum; Bayes itibar | Sipariş kalemi | İlan sayfası, yönetici |
| Rapor ve bildirim (12) | Ciro, grafik, CSV; olay bildirimleri | Sipariş, ödeme, değerlendirme | Üretici, yönetici, müşteri |
| Test ve CI (13), belgeler (14) | 320 test, her push'ta GitHub Actions | Hepsi | Geliştirici |

**Uçtan uca doğrulama.** `tests/test_final_e2e.py` bu tablonun tamamını tek bir senaryoda, gerçek bir kullanıcı
gibi yalnızca HTTP istekleriyle dener: yönetici kategori açar → üretici o kategoride fotoğraflı ürün ve ilan açar
→ yönetici hal fiyatlarını çeker → üretici fiyat önerisi alır → müşteri sipariş verip kartla öder → üreticiye
bildirim → kargo, teslim, müşteriye bildirim → müşteri yorum yazar, itibar oluşur → üretici ve yönetici raporunda
200,00 TL ve CSV satırı → yönetici yorumu gizler, itibar geri döner → stok ilanda 20→15, depoda 100→95.
Hafta 8'deki uçtan uca test yalnızca çekirdek modülleri (5-9) kapsıyordu.

**Canlı doğrulama.** `python scripts/canli_kontrol.py` canlı sitenin herkese açık sayfalarını açar ve sürümü
yazar (giriş yapmaz, hiçbir şey değiştirmez). Hafta 14'te README adımları boş bir klasörde denendi.

## 3. Sürüm yönetimi

- **Semantic Versioning:** `MAJOR.MINOR.PATCH`. Her hafta yeni özellik → MINOR (`0.9.0`, `0.10.0`…), düzeltme →
  PATCH (`0.10.1`…). Final sürüm **`1.0.0`**: "0.x" geliştirme aşaması demektir; 1.0.0 ile ilk kararlı sürüm ilan edilir.
- 20 Git etiketi (`git tag`), her birinin `CHANGELOG.md`'de karşılığı var. Bir hata çıkarsa `git checkout v0.13.1`
  ile eski bir sürüme bakılabilir.
- **Kod dondurma:** Ders planındaki sık hatalardan biri "son gün büyük değişiklik yapmak". `v1.0.0`'dan sonra
  yalnızca hata düzeltmesi (`1.0.1`), yeni özellik yok. Bu hafta da yeni özellik eklenmedi; yalnızca test, belge, betik.

## 4. Sistemin tamamı uçtan uca (taslak — kendi cümlelerimle yeniden yaz)

*Tarladan Sofraya, üreticinin malını aracısız satması için bir pazar yeri.* Üretici kayıt olur, deposundaki ürünü
(fotoğrafıyla) girer, bir kısmını fiyat ve en az sipariş miktarıyla ilana çıkarır. İlan açmadan önce
"Fiyat önerisi" sayfasına bakabilir: sistem hal fiyatlarının son 21 gününe doğrusal regresyon uygular, trend
ve 7 günlük tahmin hesaplar; yapay zekâ bu sayıları yorumlayıp "şimdi sat / bekle" önerir. Yapay zekânın cevabı
kendi kurallarımızla denetlenir; tutarsızsa kural tabanlı öneri gösterilir.

Müşteri Pazar'da arar, sepete ekler. Sepette farklı üreticilerin ürünleri varsa her üreticiye ayrı sipariş
oluşur. Sipariş, stok kontrolü ve iki stoğun düşmesiyle **tek işlemde** (transaction) kaydedilir. Ödeme kartla
(ödeme API'si, test modu); ödeme başarısızsa sipariş beklemede kalır. Üretici bildirim alır, kargolar; müşteri
teslim alınca ürünü değerlendirebilir. Yorumlar üreticinin itibar puanını değiştirir. Üretici satış raporunu
grafik ve CSV olarak görür; yönetici kategorileri, siparişleri, yorumları yönetir.

Teknik olarak: Flask, katmanlı mimari (rota → servis → repository/model), yerelde SQLite, canlıda Neon
PostgreSQL, Render'da gunicorn. Dış servislerin hepsinin sahtesi var; testler internete çıkmaz.

## 5. Mimari kararlar: artıları ve eksileri (taslak)

| Karar | Artısı | Eksisi / bedeli |
|---|---|---|
| Katmanlı mimari (rota → servis → repository) | İş kuralı tek yerde; servis testleri HTTP'siz (142 birim testi); rota ince | Küçük özellikte bile 3 dosya; yeni başlayan için fazla dolaylı |
| Flask (Django değil) | Küçük, her parçası görünür, öğrenmesi kolay | Yönetici paneli, kimlik doğrulama gibi şeyleri elle yazdım |
| Ürün ≠ ilan (depo ve satışa çıkan kısım ayrı) | Aynı ürün farklı fiyatla birden çok ilanda; olmayan mal satılamaz | Stok iki yerde; her siparişte ikisini birlikte güncellemek gerekiyor |
| Siparişte fiyat kopyalanır | İlan fiyatı sonradan değişse de eski sipariş doğru kalır | Veri tekrarı |
| Sipariş durum tablosu (`TRANSITIONS`) | Kim hangi durumdan hangisine geçebilir tek tabloda; yanlış geçiş imkânsız | Yeni durum eklemek tabloyu ve testleri değiştirmeyi gerektirir |
| Dış servis katmanı + sahte servisler | Testler hızlı, ücretsiz, anahtarsız; servis çökünce site çökmez | Sahte servis gerçeğin birebir kopyası değil (hal fiyatı yanıt biçimi varsayım) |
| Yapay zekâ + kural tabanlı yedek | Yapay zekâ yoksa/yanılırsa yine öneri var | İki yol bakım ister; yapay zekâ çıktısını doğrulamak ek kod |
| Fotoğraflar veri tabanında | Render'ın geçici diskinden etkilenmez | Veri tabanı büyür; çok fotoğrafta bulut depolama (S3 vb.) daha doğru |
| Ücretsiz barındırma (Render + Neon) | Maliyet sıfır | Site 15 dk boşta uyur, ilk açılış ~1 dk; disk geçici |

## 6. Yapay zekâyı nerede, neden kullandım (taslak)

**Üründe (Hafta 10):** Yalnızca **fiyat önerisinde**. Sebep: hal fiyatı serisini okuyup "fiyat yükseliyor, bir hafta
bekle" gibi açıklamalı bir öneri yazmak, sabit kurallardan daha anlaşılır. Sınırları:
- Sayıları yapay zekâ **hesaplamaz**; trend, tahmin, oynaklık Python'da hesaplanır, yapay zekâ yalnızca yorumlar.
- Çıktısı denetlenir (`validate_output`): geçersiz trend, gerçekçi olmayan fiyat, verilerle çelişki → reddedilir.
- Yapay zekâ yoksa, hata verirse veya reddedilirse kural tabanlı öneri; sayfada kaynağı yazar.
- Modele kişisel veri gönderilmez (yalnızca ürün türü ve fiyat serisi). Her istem ve cevap yönetici günlüğünde.
- Bilerek **kullanmadığım** yerler: fotoğraf denetimi (eklendi, sonra kaldırdım; istemedim), yapay zekâyla ürün
  görseli üretmek (alıcıyı yanıltabilir).

**Geliştirmede:** Kod, test, belge taslakları için yapay zekâ asistanı kullandım. Her hafta ne yaptığı ve benim
katkım [`AI_KULLANIM_GUNLUGU.md`](AI_KULLANIM_GUNLUGU.md)'de. Savunmada "bu kodu kim yazdı" sorusuna dürüst cevap:
günlükte ne yazıyorsa o. Ders planının uyardığı hata "yapay zekâ katkısını açıklayamamak": günlükteki her satırı
açıklayabilmem gerekiyor.

## 7. Projeyi nasıl ölçeklendiririm (taslak)

Şu an: tek sunucu, ücretsiz plan, uyuyan site. Kullanıcı artarsa sırasıyla:

1. **Ücretli plan:** uyumayan sunucu; gunicorn işçi sayısını artırmak. Kod değişmez.
2. **Fotoğrafları veri tabanından çıkarmak:** bulut depolama + CDN. `app/utils/uploads.py` tek değişecek yer.
3. **Uzun işleri arka plana almak:** yapay zekâ önerisi ve hal fiyatı çekme şu an istek içinde (bu yüzden
   `timeout=120`). Kuyruk (ör. Celery/RQ) ile arka planda, sayfa beklemez.
4. **Önbellek:** Pazar listesi ve hal fiyatları sık okunur, az değişir (Redis).
5. **Bellekteki sınırlar** (giriş kilidi, yapay zekâ günlük sınırı) birden çok sunucuda paylaşılmaz → Redis'e taşımak
   (bilinen sınırlama B-04).
6. **Veri tabanı:** sık süzülen sütunlarda indeks zaten var (`listings.status`, `orders.status`, `orders.customer_id` …); okuma yükü için okuma kopyası.

Katmanlı mimari burada işe yarıyor: bu değişikliklerin çoğu yalnızca servis veya entegrasyon katmanında.

## 8. Yeniden yapsam neyi farklı yapardım (taslak — en çok kendi deneyimin olmalı)

- **Testleri en baştan yazardım.** Hafta 13'te kapsam raporu, servis kurallarının hiç denenmediğini gösterdi.
- **Barındırmayı baştan araştırırdım.** Render'ın diski geçici, veri tabanı 30 günlük çıktı; fotoğrafları ve veri
  tabanını sonradan taşımak zorunda kaldım (v0.10.4, v0.10.8).
- **Paket sürümlerini baştan sabitlerdim.** Hafta 14'te temiz kurulum farklı bir WTForms sürümü getirdi.
- **Hafta 4'te Node.js denemesi yerine doğrudan Flask ile başlardım** (iki teknoloji arasında zaman kaybı).
- **Gerçek bir hal fiyatı kaynağını erken arardım**; bulunamadığı için fiyatlar hâlâ örnek veri.

## 9. Sunum taslağı (~10 dk sunum + demo)

**Etkili teknik sunum (araştırma):** Önce problem, sonra çözüm; slaytta az yazı, çok şekil; her teknik iddianın
canlı bir kanıtı (demo, test, kod); "neden böyle yaptım" ve "neyi yapamadım" dürüstçe; süre provayla ölçülür.

| # | Slayt | Süre | İçerik |
|---|---|---|---|
| 1 | Problem | 30 sn | Üretici aracıya düşük fiyata satıyor; ne zaman satacağını bilmiyor |
| 2 | Çözüm | 30 sn | Aracısız pazar + hal fiyatına dayalı satış zamanı önerisi |
| 3 | Mimari | 1 dk | Katman şeması (`MIMARI.md`); Render + Neon |
| 4 | Veri modeli | 30 sn | ER diyagramı, 16 tablo; ürün ≠ ilan |
| 5-6 | **Canlı demo** | 5 dk | [`DEMO_SENARYOSU.md`](DEMO_SENARYOSU.md) |
| 7 | Yapay zekâ | 1 dk | Nerede, sınırları, doğrulama, yedek (6. bölüm) |
| 8 | Kalite | 30 sn | 320 test, CI rozeti, uçtan uca test |
| 9 | Sınırlamalar ve gelecek | 30 sn | 10. bölüm + ölçeklendirme |
| 10 | Teşekkür / sorular | — | Canlı adres, GitHub |

**Olası jüri soruları** (yapay zekâ ile hazırlandı; cevaplarını kendim hazırlamalıyım):

| Soru | Nereye bakılır |
|---|---|
| İki müşteri son ürünü aynı anda alırsa ne olur? | `order_service.checkout` (tek işlem, hata olursa hepsi geri alınır), `test_checkout_race_condition_rolls_everything_back` |
| Başkasının siparişini görebilir miyim? | Sahiplik kontrolü → 404 (varlığı bile belli olmaz); `test_shop.py` |
| Parolalar nasıl saklanıyor? | Hash (Werkzeug); düz metin yok |
| Yapay zekâ yanlış fiyat söylerse? | `validate_output`, kural tabanlı yedek |
| Ödeme yarıda kesilirse çift çekim olur mu? | `Idempotency-Key`, önce `INITIATED` kaydı |
| İtibar puanı sahte yorumla şişirilebilir mi? | Yalnızca teslim alınan ürüne yorum, müşteri başına tek oy, Bayes ortalaması |
| Neden bu kadar ortam değişkeni? | Hafta 14 belgesi, 3. bölüm |
| Test kapsamı %100 değil, neden? | Hafta 13 belgesi (%94); hangi satırların çalışmadığı: `python -m pytest --cov=app --cov-report=term-missing` |
| Bu kodun ne kadarını yapay zekâ yazdı? | `AI_KULLANIM_GUNLUGU.md`; dürüst cevap |
| En zorlandığın hata? | Hafta 13 belgesi, H-10 adım adım |

## 10. Bilinen sınırlamalar (savunmada saklamadan söylenecek)

| Sınırlama | Neden |
|---|---|
| Hal fiyatları örnek veri | Çalışan ücretsiz bir kaynak bulunamadı (Hafta 9); ekranda belirtiliyor |
| Ödeme test modunda | Gerçek ödeme şirket sözleşmesi ister; API katmanı hazır |
| Canlı site uyuyor, ilk açılış ~1 dk | Ücretsiz plan |
| Canlıda yapay zekâ günlüğü sunucu yeniden başlayınca silinir | Günlük dosyada; Render diski geçici |
| Masaüstü `.exe` eski sürüm | Ders planında zorunlu değil |

## 11. Savunmadan önce kontrol listesi

- [ ] 10 dk önce canlı siteyi aç (uyanması için); `python scripts/canli_kontrol.py` → "her şey çalışıyor", sürüm `1.0.0`
- [ ] Demo hesaplarıyla giriş dene (parola: Render'daki `DEMO_PASSWORD`)
- [ ] Fiyat önerisi sayfasında kaynağın ne yazdığına bak ("Yapay zekâ" mı "Kural tabanlı" mı); ona göre anlat
- [ ] Yedek: yerelde `python run.py` hazır (internet yoksa)
- [ ] Demoyu en az bir kez baştan sona, süre tutarak prova et
- [ ] `python -m pytest` bir kez çalıştır (sunumda göstermek için sonucu hazır olsun, ~2-4 dk sürer)
- [ ] Son gün yeni özellik ekleme

## 12. Sözlü sınav soruları — kısa cevaplar (taslak)

1. **Sistemin tamamını uçtan uca anlat.** → 4. bölüm; demo bunun canlı hâli; `test_final_e2e.py` otomatik hâli.
2. **Mimari kararlarının artılarını/eksilerini değerlendir.** → 5. bölüm. En çok konuşulabilecek iki karar:
   katmanlı mimari (test edilebilirlik ↔ dolaylılık) ve ürün/ilan ayrımı (doğru stok ↔ iki yerde güncelleme).
3. **Yapay zekâyı nerede, neden kullandın?** → 6. bölüm: üründe yalnızca fiyat önerisi, yorumlama için;
   hesap Python'da, çıktı denetleniyor, yedek var. Geliştirmede asistan; günlükte kayıtlı.
4. **Projeyi nasıl ölçeklendirirsin?** → 7. bölüm: önce ücretli plan, sonra fotoğraflar bulut depolamaya,
   uzun işler kuyruğa, önbellek, bellekteki sınırlar Redis'e.
5. **Yeniden yapsan neyi farklı yapardın?** → 8. bölüm; en güçlü örnek: barındırmanın sınırlarını baştan
   araştırmamak yüzünden fotoğrafları ve veri tabanını sonradan taşımak.

## 13. Kontrol kriterleri

| Kriter | Durum | Kanıt |
|---|---|---|
| Tüm modüller entegre ve çalışıyor | ✅ | `test_final_e2e.py` (tüm modüller tek senaryoda), 320 test, GitHub Actions; canlı kontrol betiği |
| Dokümantasyon tam | ✅ | README + teknik belgeler; `test_docs.py` belgelerin koda uyduğunu her push'ta denetliyor |
| Öğrenci sistemin tamamını açıklayabiliyor | ⏳ **Bana bağlı** | 4-8. bölümleri kendi cümlelerimle yazmak, demoyu prova etmek |
