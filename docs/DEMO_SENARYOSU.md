# Final Demo Senaryosu (v1.0.0) — yaklaşık 10 dakika

**Amaç:** Sistemin tamamını, bir ürünün tarladan sofraya yolculuğu üzerinden uçtan uca göstermek.
Her adım bir önceki modülün çıktısını kullanır; aynı akışın otomatik hâli `tests/test_final_e2e.py`.
**Nerede:** Canlı site https://tarladan-sofraya.onrender.com (yedek: yerelde `python run.py`)

> Bu senaryo bir taslaktır; "Söyle" satırlarını kendi cümlelerimle söylemeliyim. En az bir kez süre tutarak prova et.
> (Vize demosu v0.8.0 için yazılmıştı; Git geçmişinde duruyor: `git show v0.8.0:docs/DEMO_SENARYOSU.md`.)

## Hazırlık (sunumdan 10 dakika önce)

1. `python scripts/canli_kontrol.py` → "her şey çalışıyor", sürüm **1.0.0**. Site uyuyorsa bu komut uyandırır (~1 dk).
2. Tarayıcıda iki pencere: **normal** (üretici, sonra yönetici) + **gizli** (müşteri). Çıkış/giriş yapmadan iki rol yan yana.

| Hesap | E-posta | Parola |
|---|---|---|
| Üretici | `uretici1@example.com` | Render'daki `DEMO_PASSWORD` |
| Müşteri | `musteri@example.com` | aynı |
| Yönetici | `yonetici@example.com` | aynı |

> **Dikkat — demo ilanları:** Canlı site her açılışta (uykudan uyanınca da) demo üreticilerin ilanlarını Pazar'dan
> kaldırır (`flask remove-demo-listings`). Bu yüzden ilan, demo sırasında canlı açılır (Adım 2). Müşteri hesabıyla
> **kendi gerçek ilanlarımdan alma**; yalnızca demoda açılan ilandan al.

---

## Adım 1 — Ziyaretçi (45 sn)
1. Ana sayfa → **Pazar**: arama ve kategori süzgeci. **Hal Fiyatları**: son fiyatlar, 7 günlük değişim.
2. Klavyede Tab'a bas → "İçeriğe geç" bağlantısı (Hafta 14 erişilebilirlik).

**Söyle:** "Pazar'da yalnızca aktif, stoğu olan, süresi dolmamış ilanlar görünür. Hal fiyatları örnek veri;
gerçek kaynağı bulamadım, ekranda da yazıyor."

## Adım 2 — Üretici: ürün → fiyat önerisi → ilan (2 dk) — normal pencere
1. `uretici1@example.com` ile giriş → **Ürünlerim** → Salkım Domates (depoda stok).
2. Kartındaki 📈 → **Fiyat önerisi**: grafik, trend, 7 gün tahmini, öneri ve **kaynağı** ("Yapay zekâ" / "Kural tabanlı").
3. **İlanlarım → Yeni ilan aç**: Salkım Domates, fiyat önerisine göre bir fiyat, miktar depodakinden fazla (ör. `5000`) → hata:
   "Depoda ilana ayrılabilecek en fazla … var". Miktarı `20` yap → ilan yayında.

**Söyle:** "Trendi Python hesaplıyor; yapay zekâ yalnızca yorumluyor ve cevabı kendi kurallarımla denetleniyor.
Ürün depodaki mal, ilan satışa çıkan kısmı; depoda olmayanı satamazsınız."

## Adım 3 — Müşteri: sepet → sipariş → ödeme (2 dk) — gizli pencere
1. `musteri@example.com` ile giriş → Pazar → az önce açılan ilan → `3` kg → **Sepete ekle** → **Siparişe geç**
   → adres `Örnek Mah. Deneme Sok. No:5 Merkez / Bingöl` (uydurma) → **Siparişi Oluştur**.
2. **Öde** → önce reddedilen kart `4000 0000 0000 0002` → hata, sipariş "ödeme bekleniyor"da kalır.
3. Tekrar **Öde** → `4111 1111 1111 1111`, `12/30`, `123` → "Ödendi".

**Söyle:** "Sipariş tek işlemde kaydediliyor: stok kontrolü, fiyatın kopyalanması, iki stoğun düşmesi. Ödeme dış bir
API'den geçiyor; başarısız olunca site çökmüyor, sipariş bekliyor ve tekrar denenebiliyor."

## Adım 4 — Üretici: bildirim → kargo (45 sn) — normal pencere
1. Sayfayı yenile → 🔔 üzerinde sayı → **Bildirimler** → "Sipariş #… ödendi" → tıkla → **Kargoya verdim**.
2. **Ürünlerim**: depodaki stok 3 kg azaldı.

## Adım 5 — Müşteri: teslim → değerlendirme (1 dk) — gizli pencere
1. 🔔 "kargoya verildi" → sipariş → **Teslim alındı**.
2. **Ürünleri değerlendirin** → önce 1 yıldız ve boş yorum → "nedenini yazın" uyarısı. Sonra 5 yıldız + kısa yorum.
3. Pazar → ilan → yorum "Satın aldı" etiketiyle, üreticinin itibar puanı.

**Söyle:** "Yorum sipariş kalemine bağlı; satın almadan yorum yapılamaz. İtibarda her müşteri tek oy ve Bayes ortalaması var."

## Adım 6 — Üretici: rapor (45 sn) — normal pencere
**Rapor** → ciro, sipariş sayısı, günlük grafik, en çok satanlar; **CSV indir** → Excel'de aç.

**Söyle:** "Ciroya yalnızca ödenmiş siparişler giriyor; yönetici panelindeki ciroyla aynı kural, testi de var."

## Adım 7 — Yönetici (1 dk) — normal pencerede çıkış → `yonetici@example.com`
1. **Panel**: her sayı başka bir modülden.
2. **Değerlendirmeler** → az önceki yorumu **Gizle** → ilan sayfasında kaybolur, itibar yeniden hesaplanır.
3. **Yapay zekâ günlüğü**: istem, ham cevap, doğrulama sonucu. **Rapor**: platform geneli.

## Adım 8 — Kalite ve sürüm (45 sn) — VS Code / GitHub
1. GitHub'da README'deki yeşil **Testler** rozeti → Actions: her push'ta 320 test.
2. `tests/test_final_e2e.py`: "Az önce gösterdiğim akışın otomatik hâli."
3. `git tag` → `v0.8.0` … `v1.0.0`; `CHANGELOG.md`.

## Kapanış
Demo bitince üretici olarak **İlanlarım** → demo ilanının ⏸ (**Satışa kapat**) düğmesi (zaten sitenin bir sonraki açılışında kaldırılır).

---

## Bir şey ters giderse

| Sorun | Çözüm |
|---|---|
| Canlı site açılmıyor / çok yavaş | 1 dakika bekle (uyku). Olmazsa yerelde `python run.py` |
| Demo hesabıyla giriş olmuyor | `DEMO_PASSWORD` Render'da tanımlı mı? Yoksa yerelde göster |
| Fiyat önerisi "Kural tabanlı" diyor | Hata değil: yapay zekâ anahtarı yok veya cevap reddedildi; sebebi sayfada yazıyor. Bunu da anlat |
| Fiyat önerisi uzun sürüyor | Yapay zekâ en fazla 60 sn bekler; düğme kilitli ve "Hesaplanıyor…" yazar |
| İnternet yok | Yerelde: `flask seed-demo` (`.env`'de `DEMO_PASSWORD`) → `python run.py`; her şey SQLite ile aynı çalışır |
