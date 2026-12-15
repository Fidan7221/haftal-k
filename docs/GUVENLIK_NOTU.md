# Kısa Güvenlik Notu (Hafta 5 — Kullanıcı Yönetimi ve Kimlik Doğrulama)

## 1. Parola saklama
- Parola veri tabanında **düz metin olarak saklanmaz**. `User.set_password` → `werkzeug.security.generate_password_hash`
  (`app/models/user.py`). Werkzeug varsayılan olarak **scrypt** algoritmasını kullanır (bcrypt gibi yavaş ve tuzlu bir hash'tir).
- Her parolaya rastgele bir **tuz (salt)** eklenir. Aynı parolayı kullanan iki kişinin hash'i farklı çıkar; hazır
  "parola → hash" tabloları (rainbow table) işe yaramaz.
- Giriş kontrolü `check_password_hash` ile yapılır: girilen parola aynı tuzla hash'lenip karşılaştırılır.
- Parola kuralı: en az 8 karakter, güçlü parola kontrolü (`app/forms/auth_forms.py` → `strong_password`).

## 2. Oturum yönetimi
- **Oturum (session)** kullanılır (Flask-Login). Giriş sonrası kullanıcının kimliği, `SECRET_KEY` ile imzalanmış bir
  çerezde tutulur; kullanıcı çerezi değiştirirse imza bozulur ve oturum geçersiz olur.
- Çerez ayarları (`config.py`): `HttpOnly` (JavaScript okuyamaz), `SameSite=Lax` (başka siteden gelen isteğe eklenmez),
  yayında `Secure` (yalnızca HTTPS).
- **Oturum süresi:** "Beni hatırla" seçilmezse oturum tarayıcı kapanınca biter; seçilirse en fazla **7 gün** sürer.
- **Çıkış** yalnızca POST + CSRF ile yapılır; başka bir site kullanıcının oturumunu kapatamaz.
- `SECRET_KEY` koda değil `.env` dosyasına yazılır; `.env` git'e gönderilmez.

**Oturum ve token farkı:** Oturumda bilgi sunucunun imzaladığı çerezle taşınır ve tarayıcı her istekte otomatik gönderir.
Token (JWT) ise istemcinin her istekte başlığa (`Authorization: Bearer ...`) eklediği imzalı bir anahtardır; daha çok
mobil uygulama ve API'lerde kullanılır. Bu proje web arayüzü olduğu için oturum seçildi.

## 3. Rol tabanlı erişim
- Roller: **müşteri (tüketici)**, **üretici**, **yönetici**.
- `@role_required(...)` dekoratörü (`app/utils/decorators.py`) **sunucu tarafında** kontrol eder; menüde bağlantının
  gizlenmesine güvenilmez.
  - Giriş yapılmamışsa → giriş sayfasına yönlendirilir.
  - Giriş var ama rol yanlışsa → **403**.
  - Başka üreticinin ürünü → **404** (ürünün var olduğu bile belli edilmez).
- Kayıt formundan yalnızca müşteri ve üretici hesabı açılır; yönetici yalnızca terminalden (`flask create-admin`).

## 4. Diğer önlemler
- Tüm formlarda **CSRF** koruması (Flask-WTF).
- Başarısız girişte "E-posta veya parola hatalı" mesajı verilir; hangi e-postanın kayıtlı olduğu belli edilmez.
- Girişten sonra `next` adresi kontrol edilir; başka bir siteye yönlendirme (open redirect) engellenir.
- Pasif hesap giriş yapamaz.

## 4.1 Hatalı giriş denemesi sınırı (kaba kuvvet saldırısına karşı)
- Aynı e-posta ile art arda **5 hatalı giriş** yapılırsa o e-posta **5 dakika kilitlenir**
  (`config.py` → `LOGIN_MAX_ATTEMPTS`, `LOGIN_LOCKOUT_MINUTES`).
- Kilitliyken parola **doğru olsa bile** giriş yapılamaz; "Çok fazla hatalı giriş denemesi yapıldı. Lütfen X dakika
  sonra tekrar deneyin." mesajı gösterilir. Böylece saldırgan binlerce parolayı hızlıca deneyemez.
- **Başarılı giriş** sayacı sıfırlar; kilit süresi dolunca kullanıcı yeniden 5 hakla başlar.
- E-posta küçük harfe çevrilerek sayılır (`AYSE@test.com` ile `ayse@test.com` aynı sayaçtır).
- Kayıtlı olmayan e-postalar da aynı şekilde kilitlenir; kilit mesajı "bu e-posta kayıtlı mı?" sorusunu ele vermez.
- Kod: `app/services/login_limiter.py` (`LoginAttemptLimiter`), kullanıldığı yer `auth_service.authenticate`.
- **Bilinen sınır:** Sayaç sunucu belleğinde tutulur; ek kütüphane veya migration gerekmez ama sunucu yeniden
  başlarsa sayaçlar sıfırlanır. Gerçek yayında veri tabanında veya Redis'te (ör. Flask-Limiter) tutulmalı, IP adresine
  göre de sınır konmalıdır. Ayrıca saldırgan bilerek 5 yanlış parola girerek başka birinin hesabını 5 dakika
  kilitleyebilir; kilit süresinin kısa tutulmasının nedeni budur.

## 4.2 OWASP Top 10 ile karşılaştırma

OWASP Top 10, web uygulamalarında en sık görülen güvenlik açıklarının listesidir (owasp.org). Bu projede:

| OWASP (2021) | Risk | Bu projede |
|---|---|---|
| A01 Erişim kontrolü hatası | Başkasının kaydını görmek/değiştirmek | `@role_required` sunucuda; başkasının siparişi/ürünü → 404; `tests/test_shop.py` |
| A02 Kriptografik hatalar | Parola veya kart bilgisinin okunması | Parola tuzlu hash; kart bilgisi hiç saklanmaz; canlıda HTTPS ve `Secure` çerez |
| A03 Enjeksiyon (SQL, XSS) | Kullanıcı girdisinin komut gibi çalışması | SQL'ler ORM ile parametreli; şablonlar HTML'i otomatik kaçırır (Jinja); CSV'de formül enjeksiyonu engelli (Hafta 12) |
| A04 Güvensiz tasarım | İş kuralının atlanabilmesi | Kurallar serviste; form atlansa da servis tekrar denetler (Hafta 13) |
| A05 Yanlış yapılandırma | Hata ayıklama modu, varsayılan anahtar, eksik tarayıcı kuralları | Canlıda `DEBUG` kapalı; `SECRET_KEY` yoksa uygulama açılmaz; her yanıtta güvenlik başlıkları (aşağıda, v1.0.1) |
| A06 Eskimiş bileşenler | Açığı bilinen paket | `requirements.txt` sürüm aralıkları (Hafta 14'te `WTForms<3.4`) |
| A07 Kimlik doğrulama hataları | Parola deneme saldırısı | 5 hatalı girişte 5 dk kilit; genel hata mesajı; oturum süresi sınırlı |
| A08 Yazılım/veri bütünlüğü | Değiştirilmiş istek | Ödeme isteği HMAC imzalı (Hafta 9); oturum çerezi `SECRET_KEY` ile imzalı |
| A09 Günlükleme eksikliği | Saldırının fark edilmemesi | **Kısmen:** yapay zekâ istekleri günlüğe yazılır; hatalı girişler sayılır ama günlüğe yazılmaz |
| A10 SSRF | Sunucunun kullanıcı adına istek atması | Kullanıcı adres girmez; dış istekler yalnızca sabit servis adreslerine |

**Güvenlik başlıkları (v1.0.1, `app/__init__.py` → `register_security_headers`):** Her yanıta eklenir.

| Başlık | Ne yapar |
|---|---|
| `Content-Security-Policy` | Sayfa yalnızca kendi sitemizden ve Bootstrap CDN'inden kod/stil yükler; satır içi JavaScript çalışmaz. Saldırgan sayfaya `<script>` sokmayı başarsa bile (XSS) tarayıcı çalıştırmaz. Formlar yalnızca bizim siteye gönderilir |
| `X-Frame-Options: DENY` (+ CSP `frame-ancestors 'none'`) | Site başka bir sayfaya gömülemez; görünmez çerçeveyle tıklatma (clickjacking) engellenir |
| `X-Content-Type-Options: nosniff` | Tarayıcı dosya türünü tahmin etmez (ör. resim diye yüklenen dosyayı betik sanmaz) |
| `Referrer-Policy` | Başka siteye geçerken tam adres (sipariş numarası vb.) gönderilmez |

Bu yüzden şablonlarda satır içi JavaScript yasak: silme onayları `onsubmit="return confirm(...)"` yerine
`data-onay="..."` özniteliğiyle `static/js/app.js`'te. `tests/test_security_headers.py` hem başlıkları hem de
şablonlarda satır içi JavaScript kalmadığını denetler.

**Yapılmayanlar (bilinen sınır):** Hatalı giriş denemeleri günlüğe yazılmıyor. `style-src`'de `'unsafe-inline'` var
(şablonlardaki `style="..."` öznitelikleri için; JavaScript'te yok).

## 5. Testler
`tests/test_auth.py`: kayıt, zayıf parola, aynı e-posta, yönetici olarak kayıt engeli, yanlış parola, çıkışın POST olması,
open redirect, giriş yapmamış kullanıcı ve yanlış rol erişimi.
Hatalı giriş sınırı testleri: 5 hatadan sonra kilit, 4 hatada kilit olmaması, kilit süresinin dolması (sahte saat ile),
başarılı girişin sayacı sıfırlaması, kilidin e-postaya özel ve büyük/küçük harf duyarsız olması, kayıtsız e-postada aynı mesaj.

## 6. Sözlü sınav kısa cevapları
1. **Parolayı neden hash'liyoruz, tuz nedir?** Veri tabanı çalınsa bile parolalar okunamasın diye. Tuz, parolaya eklenen
   rastgele değerdir; aynı parolalar farklı hash üretir.
2. **Oturum ve token farkı?** Yukarıda 2. bölüm.
3. **Rol tabanlı erişimi nasıl uyguladın?** `@role_required` dekoratörüyle, sunucu tarafında.
4. **Başarısız giriş denemesinde ne oluyor?** Genel bir hata mesajı gösterilir, sayfa tekrar açılır; hangi alanın yanlış
   olduğu söylenmez. Hatalı denemeler sayılır; art arda 5 hatada e-posta 5 dakika kilitlenir (4.1. bölüm).
5. **Yetkisiz kullanıcı korumalı sayfaya giderse?** Giriş yapmamışsa giriş sayfasına, rolü uymuyorsa 403 sayfasına gider.
6. **Kaba kuvvet (brute force) saldırısını nasıl engelledin?** Hatalı girişleri e-postaya göre sayıyorum; 5 hatadan sonra
   5 dakika boyunca doğru parola bile kabul edilmiyor. Sayaç başarılı girişte sıfırlanıyor.
