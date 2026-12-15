# Dağıtım (Canlı Yayın) Rehberi

**Canlı adres:** https://tarladan-sofraya.onrender.com
**Kurulum:** Web servisi **Render**'da (ücretsiz plan), veritabanı **Neon**'da (ücretsiz PostgreSQL, süresi dolmaz).
Kredi kartı gerekmez. Sıfırdan kurulum yaklaşık 20 dakika sürer.

> Hafta 7'de veritabanı da Render'daydı. Render'ın ücretsiz PostgreSQL'i 30 gün sonra silindiği için
> (1 Aralık 2026) veriler Hafta 10 sonunda Neon'a taşındı (v0.10.8). Bu rehber bugünkü kurulumu anlatır.

## 1. Yerelde ve canlıda ne değişiyor?

| | Yerel | Canlı |
|---|---|---|
| Web sunucusu | `python run.py` (Flask geliştirme sunucusu) | `gunicorn run:app` (`gunicorn.conf.py`: istek başına 120 sn) |
| Veritabanı | SQLite `instance/app.db` | PostgreSQL (Neon) |
| Tabloları kim kurar? | `flask db upgrade` | Aynı komut, her açılışta otomatik (`render.yaml` → `startCommand`) |
| Ayarlar | `.env` dosyası (git'e gönderilmez) | Render panelindeki **Environment** değişkenleri |
| Mod | `FLASK_ENV=development` (DEBUG açık) | `FLASK_ENV=production` (DEBUG kapalı, çerezler yalnızca HTTPS) |
| Fotoğraflar | veritabanında | veritabanında (Render'ın diski geçici olduğu için) |

Render her açılışta şunları sırayla çalıştırır (`render.yaml`):
`flask db upgrade` → `flask seed-db` → `flask seed-demo` → `flask remove-demo-listings` → `flask fetch-prices --days 60` → `gunicorn`.
Hepsi tekrar çalıştırmaya dayanıklıdır; var olan veriyi ikinci kez eklemez.

## 2. Ortam değişkenleri (canlı)

| Değişken | Örnek / değer | Zorunlu | Kim belirler |
|---|---|---|---|
| `FLASK_APP` | `run.py` | evet | `render.yaml` |
| `FLASK_ENV` | `production` | evet | `render.yaml` |
| `PYTHON_VERSION` | `3.12.7` | evet | `render.yaml` |
| `SECRET_KEY` | uzun rastgele metin | **evet** (yoksa uygulama bilerek açılmaz) | Render üretir (`generateValue`) |
| `DATABASE_URL` | `postgresql://kullanici:parola@ep-xxx.aws.neon.tech/neondb?sslmode=require` | **evet** | Siz girersiniz (Neon → Connect) |
| `DEMO_PASSWORD` | en az 8 karakter | hayır (boşsa demo hesap oluşmaz) | Siz girersiniz |
| `USE_MOCK_APIS` | `1` | hayır (varsayılan 1) | `render.yaml` |
| `GEMINI_API_KEY` | Google AI Studio anahtarı | hayır (boşsa kural tabanlı öneri) | Siz girersiniz |
| `ANTHROPIC_API_KEY` | Claude anahtarı | hayır | Siz girersiniz |

Tüm değişkenlerin tam listesi (yerel dahil): [README → Ortam değişkenleri](../README.md#ortam-değişkenleri).

> Gizli değerler (parola, anahtar, veritabanı adresi) **asla koda veya git'e yazılmaz**. Hafta 14'te git geçmişinin
> tamamı tarandı; gerçek bir anahtar bulunmadı.

## 3. Sıfırdan kurulum (projeyi başka biri yayına alacaksa)

1. **GitHub:** Depoyu kendi hesabınıza kopyalayın (Fork) ya da kendi deponuza gönderin.
2. **Neon (veritabanı):** https://neon.tech → kaydolun → **New project**. Bölge olarak mümkünse Render'a yakın bir yer
   (ör. AWS US West 2 / Oregon) seçin; yalnızca Postgres açık kalsın. Proje açılınca **Connect** → **Connection pooling
   kapalı** → `postgresql://...` adresini kopyalayın.
   - Neon sayfası "Bir şeyler ters gitti" gösterirse tarayıcının otomatik çevirisini kapatın.
3. **Render (web servisi):** https://render.com → GitHub ile giriş → **New → Blueprint** → depoyu seçin.
   Render `render.yaml`'ı okur ve sizden `sync: false` olan değerleri ister:
   - `DATABASE_URL`: 2. adımdaki Neon adresi
   - `DEMO_PASSWORD`: demo hesapların parolası (ör. `Demo-2026-xyz`)
   - `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`: isteğe bağlı, boş bırakılabilir
4. **Apply** → ilk kurulum 3-5 dakika sürer. **Logs**'ta `Running upgrade ...` ve `Listening at` satırlarını görün.
5. Siteyi açın, alt köşedeki sürümü kontrol edin, demo hesaplarla girin (`uretici1@example.com`, `musteri@example.com`,
   `yonetici@example.com`; parola: `DEMO_PASSWORD`).

## 4. Güncelleme

`main` dalına her push'ta Render siteyi kendiliğinden yeniden kurar (**Auto-Deploy**). GitHub'da testler de çalışır
(**Actions → Testler**). Yeni bir migration varsa açılışta `flask db upgrade` uygular. Render bir push'u görmezse:
**Manual Deploy → Deploy latest commit**.

## 5. Sık karşılaşılan sorunlar

| Belirti | Neden | Çözüm |
|---|---|---|
| İlk açılış 30-50 sn sürüyor | Ücretsiz planda site 15 dk boşta kalınca uyur | Normal; ilk istek uyandırır |
| Tarayıcıda 503, yanıt başlığında `hibernate-wake-error` | Uyandırma sırasında geçici sorun | 30 sn sonra yenileyin; sürerse **Logs** |
| Uzun işlemlerde 503 | İstek sunucu sınırını aştı | `gunicorn.conf.py` `timeout = 120` (v0.10.3) |
| "Yapay zekâ zamanında yanıt vermedi" | Model yavaş | Varsayılan hızlı model `gemini-3.5-flash-lite` (v0.10.6) |
| Yüklenen fotoğraf kayboldu | Render'ın diski geçici | v0.10.4'ten beri fotoğraflar veritabanında |
| Kurulum kırmızı çarpıyla bitti | Genelde `DATABASE_URL` yanlış veya eksik | Deploy satırına tıklayın, günlükteki ilk hatayı okuyun |
| `SECRET_KEY ortam değişkeni tanımlanmamış` | Canlıda zorunlu | Environment'ta `SECRET_KEY` (Generate) |

## 6. Temel dağıtım seçenekleri (neden Render + Neon?)

| Seçenek | Artı | Eksi |
|---|---|---|
| **Render** (seçilen, web) | GitHub'dan otomatik kurulum, `render.yaml` ile tanım, ücretsiz HTTPS | Ücretsiz planda uyku ve geçici disk; ücretsiz PostgreSQL 30 gün |
| **Neon** (seçilen, veritabanı) | Ücretsiz PostgreSQL, süresi dolmaz | Ayrı bir hizmet; bağlantı adresini elle girmek gerekir |
| PythonAnywhere | Python'a özel, kolay | Ücretsiz planda dış internete erişim kısıtlı (yapay zekâ API'si için sorun) |
| Fly.io / Railway | Kalıcı disk, Docker | Kart veya kredi gerekebilir; daha teknik |
| Kendi sunucusu (VPS) | Tam kontrol | Bakım, güvenlik güncellemeleri ve HTTPS sizin işiniz |
| Masaüstü `.exe` (`build_exe.py`) | İnternetsiz, tek tık | Yalnızca o bilgisayar; çok kullanıcılı değil |

**Karar:** Ders projesi için ücret ödemeden, GitHub'a push ile kendiliğinden güncellenen bir adres istendi. Render'ın
eksiklerini proje içinde giderdik: fotoğraflar veritabanında, veritabanı Neon'da, uzun istekler için zaman aşımı ayarı.
