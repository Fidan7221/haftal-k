# Hafta 14 — Dokümantasyon, Arayüz İyileştirme ve Dağıtım Hazırlığı

**Amaç:** Projeyi başka birinin README'den kurup çalıştırabileceği, belgeleri güncel, arayüzü daha kullanışlı ve
yayına hazır hâle getirmek.
**Sürüm:** `v0.14.0` · **Sonuç:** 317 test (140 birim, 177 entegrasyon), hepsi geçiyor

## 1. Teslim edilenler

| Çıktı | Nerede |
|---|---|
| Tam README (kurulum rehberi) | [`README.md`](../README.md) — sıfırdan yazıldı |
| Teknik dokümantasyon | [`MIMARI.md`](MIMARI.md) (mimari, modüller), [`API.md`](API.md) (53 adres, CLI komutları), [`ER_DIYAGRAMI.md`](ER_DIYAGRAMI.md) (16 tablo) |
| Dağıtım rehberi | [`CANLI_YAYIN.md`](CANLI_YAYIN.md) — Render + Neon, ortam değişkenleri, sorun giderme |
| Güncellenmiş arayüz | Bu belgenin 4. bölümü |
| Belgeler güncel mi denetimi | `tests/test_docs.py` (11 test) |
| Erişilebilirlik denetimi | `tests/test_accessibility.py` (4 test, 28 sayfa × 4 rol) |

## 2. README

Eski README haftalık notlarla büyümüştü: Hafta 4'teki Node.js denemesinin 212 satırı en üstteydi, kurulum
adımları dağınıktı, bazı ortam değişkenleri ve komutlar hiç yazılmamıştı. Hafta 4 bölümü
[`HAFTA4_VERITABANI.md`](HAFTA4_VERITABANI.md)'ye taşındı; README yeniden yazıldı.

| Bölüm | Neden var |
|---|---|
| Başlık, kısa tanım, canlı adres, CI rozeti, sürüm | Okuyan ilk 10 saniyede projenin ne olduğunu ve çalışıp çalışmadığını görür |
| Özellikler (role göre) | Kim ne yapabilir; demo öncesi beklenti |
| Hızlı kurulum (Windows ve macOS/Linux) | Kopyala-yapıştır komutlar; işletim sistemine göre farklı olan satırlar tabloda yan yana |
| Ortam değişkenleri | 16 değişkenin hepsi: zorunlu mu, varsayılanı, ne işe yarar |
| Komutlar | Tüm `flask` komutları |
| Testler | Nasıl çalıştırılır, birim/entegrasyon ayrımı |
| Canlıya alma | Kısa özet + ayrıntılı rehbere bağlantı |
| Proje yapısı, Belgeler | Kodu ve belgeleri okumaya nereden başlanır |
| Sorun giderme | Kurulumda en sık çıkan hatalar ve çözümleri |
| Haftalara göre durum | Ders planı ile proje arasındaki bağ |

**README'nin eskimesini önlemek:** Belgeler zamanla koddan geri kalır. `tests/test_docs.py` bunu yakalar:

| Test | Başarısız olursa |
|---|---|
| Koddaki her ortam değişkeni README'de ve `.env.example`'da var mı | Yeni bir değişken eklenip belgelenmemiş |
| Her `flask` komutu README'de var mı | Yeni komut belgelenmemiş |
| Her adres (`route`) `docs/API.md`'de var mı | Yeni sayfa belgelenmemiş |
| ER diyagramı modellerden üretilenle aynı mı | Tablo/sütun değişmiş; `python -m scripts.er_diyagrami --yaz` çalıştırılmalı |
| Belgelerdeki bağlantılar var olan dosyaları mı gösteriyor | Dosya taşınmış/silinmiş |
| `.env.example`'da gerçek parola/anahtar yok mu | Biri gerçek değeri örnek dosyaya yazmış |

Bu testler ilk çalıştırmada eski belgelerde gerçek hatalar buldu: ER diyagramında veri tabanında olmayan
sütunlar (`price_predictions.action`, `payments.idempotency_key`), "kartın son 4 hanesi saklanır" (saklanmıyor),
eksik iki tablo (`product_images`, `notifications`); `.env.example`'da eksik `AI_ENABLED`.

## 3. Ortam değişkenleri ve gizli bilgiler

Ayarlar koda değil ortam değişkenlerine yazılır. Böylece:

1. **Gizli bilgi git'e girmez.** `SECRET_KEY`, `DATABASE_URL` (içinde parola var), `GEMINI_API_KEY` yalnızca
   bilgisayardaki `.env` dosyasında (`.gitignore`'da) ve Render panelinde durur.
2. **Aynı kod her ortamda çalışır.** Yerelde SQLite + sahte servisler, canlıda Neon PostgreSQL; kod değişmez,
   yalnızca değişkenler değişir.
3. **Anahtar sızarsa** yalnızca panelde değiştirilir; kodu değiştirmeye, yeniden göndermeye gerek yoktur.

`.env.example` yalnızca değişkenlerin **adlarını** ve açıklamalarını içerir, değer içermez.

**Gizli bilgi denetimi (Hafta 14):** Git geçmişindeki 30 commit'in tamamı tarandı (parola, `api_key`, `sk-`,
`AIza`, `postgres://…@`, `.env`, `.db` dosyaları).

| Kontrol | Sonuç |
|---|---|
| Koddaki/belgedeki gerçek anahtar veya parola | Yok (tek eşleşme `.env.example`'daki boş yer tutucu) |
| Git'e girmiş `.env`, `tasima.env`, `.db` dosyası | Hiç girmemiş |
| Kişisel bilgi | `CANLI_YAYIN.md`'deki bilgisayar klasör yolu kaldırıldı |
| Veri taşımasında kullanılan `tasima.env` | Silindi; içindeki Neon parolası sıfırlandı (eski parolanın geçersiz olduğu denendi) |

## 4. Arayüz ve kullanılabilirlik iyileştirmeleri

Sayfalar, her rolle (ziyaretçi, müşteri, üretici, yönetici) açılıp HTML'leri bir denetim betiğiyle tarandı.
Betik sonra `tests/test_accessibility.py` testine dönüştü; yeni bir sayfa bu hataları yaparsa test başarısız olur.

| Sorun | Kimi etkiliyordu | Yapılan |
|---|---|---|
| Arama kutularının etiketi yoktu (yalnızca yer tutucu yazı) | Ekran okuyucu kullananlar kutunun ne olduğunu duyamıyordu | `aria-label="Ürün veya ilan ara"`, `"Ürün adında ara"` |
| Profildeki e-posta alanı etiketsizdi, neden değiştirilemediği yazmıyordu | Herkes | `<label for>` + "Giriş adresinizdir; değiştirilemez." açıklaması |
| İlan kartlarında her ilana iki bağlantı (resim + başlık) | Klavye ve ekran okuyucu kullananlar her ilanı iki kez geçiyordu | Resim bağlantısı sekme sırasından çıkarıldı (`tabindex="-1"`, `aria-hidden`) |
| Menüde hangi sayfada olunduğu belli değildi | Herkes | Bulunulan sayfanın bağlantısı kalın ve altı çizili; ekran okuyucuya `aria-current="page"` |
| Klavyeyle gezenler her sayfada 12 menü bağlantısını geçmek zorundaydı | Klavye kullananlar | Sayfanın başında **"İçeriğe geç"** bağlantısı (Tab'a basınca görünür) |
| Klavye odağı zor görünüyordu | Klavye kullananlar | Odaklanan bağlantı/düğmede belirgin sarı çerçeve (`:focus-visible`) |
| Ödeme, fiyat önerisi, hal fiyatı güncelleme, sipariş onayı birkaç saniye sürerken düğme tekrar tıklanabiliyordu | Herkes; ödemede çift tıklama | Form gönderilince düğme kilitlenir, "Ödeme yapılıyor…" gibi yazı ve dönen simge görünür (`static/js/app.js`, `data-yukleniyor`) |

Denetimin her sayfada aradığı: açıklamasız (`alt`'sız) resim, etiketsiz form alanı, adı olmayan bağlantı/düğme
(yalnızca simge), tekrarlanan `id`, tam bir `h1`. Otomatik denetim renk karşıtlığı veya anlamlı okuma sırası gibi
konuları ölçemez; bunlar elle bakılarak kontrol edilir.

**Erişilebilirlik temelleri (araştırma):** WCAG'ın dört ilkesi — algılanabilir (resme alt metin, yeterli
renk karşıtlığı), işletilebilir (her şey klavyeyle yapılabilmeli, odak görünmeli), anlaşılır (alan etiketleri,
açık hata mesajları), sağlam (doğru HTML öğeleri; ekran okuyucu düğmenin düğme olduğunu bilmeli).

## 5. Başka biri projeyi nasıl çalıştırır (kurulum denemesi)

README'deki adımlar, projenin git'teki dosyalarıyla **boş bir klasörde, yeni bir sanal ortamda** harfiyen izlendi
(`.env` ve veri tabanı yoktu): `python -m venv venv` → `pip install -r requirements.txt` → `.env.example`'ı `.env`
olarak kopyala, `SECRET_KEY` ve `DEMO_PASSWORD` yaz → `flask db upgrade` → `flask seed-db` → `flask seed-demo` →
`flask fetch-prices --days 60` → `python run.py` → `python -m pytest`.

| Adım | Sonuç |
|---|---|
| Paket kurulumu, tablolar, başlangıç ve demo verisi, hal fiyatları | Hatasız (6 ilan, 660 fiyat kaydı) |
| `python run.py` | `http://127.0.0.1:5000` açıldı; ana sayfa, Pazar, hal fiyatları 200; demo üreticiyle giriş ve panel çalıştı |
| `python -m pytest` | Tüm testler geçti |
| **Bulunan sorun** | Temiz kurulum WTForms **3.3.2** indirdi (geliştirme bilgisayarında 3.2.2) ve yüzlerce uyarı verdi: 3.4 sürümü formlardaki `SelectField` seçeneklerinin biçimini kaldıracak. Render da her güncellemede paketleri sıfırdan kurduğu için 3.4 çıktığında canlı site bozulabilirdi. `requirements.txt`'e `WTForms>=3.1,<3.4` eklendi. |

Ders: "bende çalışıyor" yeterli değil; sürüm aralığı açık bırakılan paketler, başkasının bilgisayarında farklı sürümle kurulur.

İnternet yalnızca `pip install` için gerekir. Ödeme, hal fiyatı ve yapay zekâ varsayılan olarak sahte servisle
çalıştığı için hiçbir anahtar olmadan bütün özellikler denenebilir.

## 6. Dağıtım hazırlığı

| Konu | Durum |
|---|---|
| Sunucu | Render (web servisi, gunicorn, `gunicorn.conf.py`'de `timeout=120`) |
| Veri tabanı | Neon PostgreSQL (`DATABASE_URL`, `?sslmode=require`) |
| Açılışta | `render.yaml`: `flask db upgrade` → `seed-db` → `seed-demo` → `remove-demo-listings` → `fetch-prices` → gunicorn |
| Gizli değişkenler | Render panelinde (`sync: false`); `render.yaml`'da değer yok |
| Testler | Her push'ta GitHub Actions; kırmızıysa canlıya çıkmadan görülür |

**Dağıtım seçenekleri (araştırma):** Render (ücretsiz, git'ten otomatik kurulum, ama 15 dk boşta uyur ve disk
geçicidir), PythonAnywhere (ücretsiz, uyumaz ama sınırlı dış internet), Railway/Fly.io (ücretli veya kısıtlı deneme),
kendi sunucusu (VPS; tam denetim ama bakım sizde). Seçim ve karşılaştırma: [`CANLI_YAYIN.md`](CANLI_YAYIN.md).

**Bu projede yaşanmış dağıtım sorunları** (sözlü sınav için):

| Sorun | Belirti | Çözüm |
|---|---|---|
| Render ücretsiz veri tabanının süresi doldu (30 gün) | Veriler silinecekti | Veri tabanı Neon'a taşındı (`v0.10.8`) |
| Render'da disk geçici | Yüklenen ürün fotoğrafları güncellemeden sonra kayboluyordu | Fotoğraflar veri tabanına alındı (`v0.10.4`) |
| gunicorn'un 30 sn sınırı | Yapay zekâ önerisi 503 veriyordu | `timeout=120` |
| Uyuyan servis | İlk açılış ~1 dk | Ücretsiz planın sınırı; demo öncesi siteyi bir kez açmak |
| Paketin yeni sürümü (bulundu, henüz yaşanmadı) | Render her kurulumda en yeni uygun sürümü indirir; WTForms 3.4 formları bozabilirdi | `requirements.txt`'te üst sınır `<3.4` (5. bölüm) |

## 7. Sözlü sınav soruları ve cevapları

**1. README'de hangi bölümler bulunmalı?**
Projenin ne olduğu, nasıl kurulduğu (gereksinimler ve kopyala-yapıştır komutlar), hangi ayarlara (ortam
değişkenlerine) ihtiyaç duyduğu, nasıl çalıştırılıp test edildiği, nasıl yayına alındığı, klasör yapısı ve sık
karşılaşılan sorunlar. Bizim README'de ayrıca role göre özellikler, demo hesaplar ve haftalık durum tablosu var.

**2. Ortam değişkenleri neden kullanılır?**
Parola ve anahtarların git'e girmemesi için; aynı kodun yerelde SQLite ile, canlıda PostgreSQL ile değişmeden
çalışması için; sızan bir anahtarın koda dokunmadan değiştirilebilmesi için. Bizde `.env` (git'te yok) ve Render paneli.

**3. Başka bir kullanıcı projeyi nasıl çalıştırır?**
`git clone` → `python -m venv venv` ve etkinleştirme → `pip install -r requirements.txt` → `.env.example`'ı `.env`
yapıp `SECRET_KEY` yazma → `flask db upgrade`, `flask seed-db`, `flask seed-demo`, `flask fetch-prices --days 60` →
`python run.py`. Anahtar gerekmez; dış servisler sahte modda çalışır. Bu adımlar boş bir klasörde denendi (5. bölüm).

**4. Hangi kullanılabilirlik iyileştirmesi yapıldı?**
Örnek: ödeme düğmesine basınca düğme kilitleniyor ve "Ödeme yapılıyor…" yazıyor; önceden işlem sürerken tekrar
tıklanabiliyordu. Ayrıca arama kutularına etiket, menüde bulunulan sayfanın işaretlenmesi, "İçeriğe geç" bağlantısı,
belirgin klavye odağı (4. bölüm). Bunların bozulmaması `tests/test_accessibility.py` ile denetleniyor.

**5. Dağıtımda karşılaşılabilecek bir sorun nedir?**
Ücretsiz sunucuda disk geçicidir: Render'da yüklenen fotoğraflar güncellemeden sonra siliniyordu; fotoğrafları veri
tabanına alarak çözdük. Diğerleri: unutulan ortam değişkeni (`SECRET_KEY` yoksa uygulama canlıda açılmaz), migration
çalıştırılmaması, paketin yeni sürümünün kodu bozması (WTForms'u bu yüzden sabitledik), ücretsiz veri tabanının süresinin dolması (Neon'a taşıdık), sunucu zaman aşımı (6. bölüm).

## 8. Kontrol kriterleri

| Kriter | Durum | Kanıt |
|---|---|---|
| Proje README ile kurulabiliyor | ✅ | Boş klasörde README adımları izlendi (5. bölüm) |
| Dokümantasyon güncel | ✅ | `tests/test_docs.py`: ortam değişkenleri, komutlar, adresler, ER diyagramı, bağlantılar koda göre denetleniyor; CI her push'ta çalıştırıyor |
| Gizli anahtar repoda yok | ✅ | Git geçmişi tarandı (3. bölüm); `.env.example` testi |
