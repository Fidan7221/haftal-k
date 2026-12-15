# Adresler (HTTP API), komutlar ve dış servisler

Uygulama sunucu tarafında HTML üreten bir web uygulamasıdır. Ayrı bir JSON API'si yoktur; bu belgedeki "API",
uygulamanın dışarıya açtığı adresler (URL), terminal komutları ve kullandığı dış servislerdir.
`tests/test_docs.py`, uygulamadaki **her adresin** bu belgede yazdığını kontrol eder.

## Genel kurallar

| Konu | Kural |
|---|---|
| Durum değiştiren istek | Hepsi `POST` ve form içinde **CSRF anahtarı** taşır (Flask-WTF). Anahtarsız istek: 400 |
| Giriş yapılmamışsa | Giriş sayfasına yönlendirilir (302), sonra istenen sayfaya geri döner |
| Rol yanlışsa | 403 sayfası (`@role_required`) |
| Başkasının kaydı | **404** (403 değil): o numarada bir kaydın olup olmadığı bile belli olmaz |
| Dosya yükleme | En fazla 5 MB (413), yalnızca gerçek JPG/PNG/WEBP |
| Yönlendirme | Yalnızca site içi adreslere (açık yönlendirme engelli: giriş sonrası `next`, bildirim bağlantısı) |

Yetki sütunu: **Herkes** · **Giriş** (herhangi bir rol) · **Müşteri** · **Üretici** · **Yönetici** · **Ziyaretçi** (yalnızca giriş yapmamış).

## Genel sayfalar

| Yöntem | Adres | Yetki | Açıklama |
|---|---|---|---|
| GET | `/` | Herkes | Ana sayfa, son ilanlar |
| GET | `/ilanlar` | Herkes | Pazar: arama (`?q=`), kategori (`?kategori=`), sayfalama (`?sayfa=`) |
| GET | `/ilanlar/<int:listing_id>` | Herkes | İlan detayı, üretici itibarı, yorumlar |
| GET | `/hal-fiyatlari` | Herkes | Son hal fiyatları ve 7 günlük değişim |
| GET | `/urun-resmi/<int:image_id>` | Herkes | Ürün fotoğrafı (veritabanından; 1 gün önbellek) |
| GET | `/panel` | Giriş | Rolüne uygun panele yönlendirir |
| GET | `/bildirimler` | Giriş | Kullanıcının bildirimleri |
| GET | `/bildirimler/<int:notification_id>` | Giriş | Bildirimi okundu yapar ve ilgili sayfaya gider (yalnızca kendi bildirimi) |
| POST | `/bildirimler/okundu` | Giriş | Tümünü okundu say |

## Kimlik doğrulama (`/auth`)

| Yöntem | Adres | Yetki | Açıklama |
|---|---|---|---|
| GET, POST | `/auth/register` | Ziyaretçi | Kayıt (müşteri veya üretici; yönetici formdan açılamaz) |
| GET, POST | `/auth/login` | Ziyaretçi | Giriş; 5 hatalı denemede e-posta 5 dk kilitlenir |
| POST | `/auth/logout` | Giriş | Çıkış |

## Müşteri

| Yöntem | Adres | Yetki | Açıklama |
|---|---|---|---|
| GET | `/musteri/panel` | Müşteri | Müşteri paneli |
| GET | `/sepet/` | Müşteri | Sepet |
| POST | `/sepet/ekle/<int:listing_id>` | Müşteri | Sepete ekle (`quantity`); en az sipariş ve stok kontrolü |
| POST | `/sepet/kalem/<int:item_id>/guncelle` | Müşteri | Miktarı değiştir (0 = çıkar) |
| POST | `/sepet/kalem/<int:item_id>/sil` | Müşteri | Kalemi çıkar |
| GET, POST | `/sepet/odeme` | Müşteri | Teslimat adresi → sipariş(ler) oluşur (üretici başına bir sipariş) |
| GET | `/siparislerim` | Müşteri | Siparişlerim |
| GET | `/siparislerim/<int:order_id>` | Müşteri | Sipariş detayı, değerlendirme formu |
| GET, POST | `/siparislerim/<int:order_id>/odeme` | Müşteri | Kartla ödeme (test modunda test kartları) |
| POST | `/siparislerim/<int:order_id>/kalem/<int:item_id>/degerlendir` | Müşteri | 1-5 puan ve yorum (yalnızca teslim edilmiş, 30 gün içinde) |

## Üretici (`/uretici`)

| Yöntem | Adres | Yetki | Açıklama |
|---|---|---|---|
| GET | `/uretici/panel` | Üretici | Üretici paneli (özet, itibar) |
| GET, POST | `/uretici/profil` | Üretici | Çiftlik ve iletişim bilgileri |
| GET | `/uretici/urunler` | Üretici | Ürünlerim (arama, kategori) |
| GET, POST | `/uretici/urunler/yeni` | Üretici | Yeni ürün (fotoğraf isteğe bağlı) |
| GET, POST | `/uretici/urunler/<int:product_id>/duzenle` | Üretici | Ürün düzenle |
| POST | `/uretici/urunler/<int:product_id>/stok` | Üretici | Hızlı stok güncelleme |
| POST | `/uretici/urunler/<int:product_id>/sil` | Üretici | Sil (siparişi varsa arşivlenir) |
| GET, POST | `/uretici/urunler/<int:product_id>/fiyat-onerisi` | Üretici | Fiyat trendi ve satış zamanı önerisi; POST = yeniden hesapla |
| GET | `/uretici/ilanlar` | Üretici | İlanlarım |
| GET, POST | `/uretici/ilanlar/yeni` | Üretici | Yeni ilan (`?urun=` ile ürün seçili gelir) |
| GET, POST | `/uretici/ilanlar/<int:listing_id>/duzenle` | Üretici | İlan düzenle |
| POST | `/uretici/ilanlar/<int:listing_id>/<action>` | Üretici | `action`: `kapat`, `ac`, `sil` (siparişi olan ilan silinmez, kapatılır) |
| GET | `/uretici/siparisler` | Üretici | Gelen siparişler (`?durum=`) |
| GET | `/uretici/siparisler/<int:order_id>` | Üretici | Sipariş detayı |
| GET | `/uretici/degerlendirmeler` | Üretici | Aldığı değerlendirmeler ve itibar |
| GET | `/uretici/rapor` | Üretici | Satış raporu (`?gun=7\|30\|90`) |
| GET | `/uretici/rapor.csv` | Üretici | Raporun CSV'si (Excel uyumlu) |

## Sipariş durumu (müşteri, üretici, yönetici)

| Yöntem | Adres | Yetki | Açıklama |
|---|---|---|---|
| POST | `/siparis/<int:order_id>/durum` | Giriş (siparişle ilgisi olan) | `new_status`: `shipped`, `delivered`, `cancelled`. Kim hangi geçişi yapabilir: `order_service.TRANSITIONS`. `paid` yalnızca ödeme formuyla olur |

## Yönetici (`/yonetici`)

| Yöntem | Adres | Yetki | Açıklama |
|---|---|---|---|
| GET | `/yonetici/panel` | Yönetici | Özet: kullanıcı, ürün, ilan, sipariş, ciro |
| GET | `/yonetici/siparisler` | Yönetici | Tüm siparişler (`?durum=`) |
| GET | `/yonetici/siparisler/<int:order_id>` | Yönetici | Sipariş detayı |
| GET | `/yonetici/kategoriler` | Yönetici | Kategoriler |
| GET, POST | `/yonetici/kategoriler/yeni` | Yönetici | Yeni kategori |
| GET, POST | `/yonetici/kategoriler/<int:category_id>/duzenle` | Yönetici | Kategori düzenle |
| POST | `/yonetici/kategoriler/<int:category_id>/sil` | Yönetici | Kategori sil (ürünü olan silinmez) |
| GET | `/yonetici/degerlendirmeler` | Yönetici | Değerlendirmeler (`?gizli=1`) |
| POST | `/yonetici/degerlendirmeler/<int:review_id>/gorunurluk` | Yönetici | Gizle / yayına al; itibar yeniden hesaplanır |
| POST | `/yonetici/fiyatlar/guncelle` | Yönetici | Hal fiyatlarını çek (en sık dakikada bir) |
| GET | `/yonetici/ai-gunlugu` | Yönetici | Yapay zekâ istem ve çıktıları |
| GET | `/yonetici/rapor` | Yönetici | Platform satış raporu |
| GET | `/yonetici/rapor.csv` | Yönetici | Platform raporunun CSV'si |

## Terminal komutları (`flask ...`)

| Komut | Açıklama |
|---|---|
| `db upgrade` | Migration'ları uygular |
| `seed-db` | Roller ve kategoriler |
| `seed-demo` | Demo hesap ve ilanlar (`DEMO_PASSWORD`) |
| `remove-demo-listings` | Demo ilanlarını kaldırır |
| `create-admin` | Yönetici hesabı |
| `fetch-prices [--days N] [--force]` | Hal fiyatlarını çeker |
| `recompute-reputation` | İtibar puanlarını yeniden hesaplar |

## Dış servisler

| Servis | Ne için | Ayar | Kod | Belge |
|---|---|---|---|---|
| Hal fiyatı API'si | Günlük fiyatlar | `PRICE_API_URL`, `PRICE_API_KEY` (`USE_MOCK_APIS=0`) | `app/integrations/price_api.py` | [Hafta 9](HAFTA9_API_ENTEGRASYONU.md) |
| Ödeme API'si | Kartla ödeme, iade | `PAYMENT_API_URL`, `PAYMENT_API_KEY`, `PAYMENT_SECRET_KEY` | `app/integrations/payment_api.py` | [Hafta 9](HAFTA9_API_ENTEGRASYONU.md) |
| Google Gemini | Satış zamanı önerisi | `GEMINI_API_KEY`, `AI_MODEL` | `app/ai/llm_advisor.py` (`call_gemini`) | [Hafta 10](HAFTA10_YAPAY_ZEKA.md) |
| Anthropic Claude | Gemini yerine | `ANTHROPIC_API_KEY` | `app/ai/llm_advisor.py` (`call_anthropic`) | [Hafta 10](HAFTA10_YAPAY_ZEKA.md) |

Her dış istekte zaman aşımı vardır; geçici hatalar (zaman aşımı, 429, 5xx) sınırlı kez yeniden denenir, kalıcı
hatalar (401, 400) denenmez (`app/integrations/http.py`). Varsayılan ve testlerde sahte servisler kullanılır.
Örnek istek ve yanıtlar: [Hafta 9, Bölüm 5.1](HAFTA9_API_ENTEGRASYONU.md).
