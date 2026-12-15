# ER Diyagramı (veri modeli)

Veritabanında **16 tablo** var. Aşağıdaki diyagram `app/models/` içindeki model tanımlarından **otomatik üretilir**
(`python -m scripts.er_diyagrami --yaz`). `tests/test_docs.py` belgedeki diyagramın modellerle birebir aynı olduğunu
kontrol eder: bir tablo veya sütun değişip belge güncellenmezse test başarısız olur.

GitHub ve VS Code (Markdown Preview Mermaid Support eklentisiyle) Mermaid kodunu doğrudan çizer.

> Hafta 14 notu: Hafta 3'te elle çizilen diyagram ve resmi eskimişti. Yeni tablolar (`product_images`, `notifications`)
> eksikti; olmayan sütunlar vardı (`price_predictions.action`, `payments.idempotency_key`). O yüzden diyagram artık
> koddan üretiliyor.

## Gösterim

| Sembol | Anlamı |
|---|---|
| `\|\|--o{` | bire-çok (bir rolün sıfır veya çok kullanıcısı) |
| `\|\|--o\|` | bire-bir, isteğe bağlı (yabancı anahtar benzersiz: her kullanıcının en fazla bir üretici profili) |
| PK / FK / UK | birincil anahtar / yabancı anahtar / benzersiz |
| Bağlantı etiketi | ilişkiyi kuran yabancı anahtar sütunu |

Her tabloda ayrıca `created_at` ve `updated_at` sütunları vardır (`BaseModel`); diyagram kalabalık olmasın diye gösterilmez.

<!-- ER-BASLANGIC: bu blok scripts/er_diyagrami.py ile üretilir, elle düzenlemeyin -->
```mermaid
erDiagram
    CARTS ||--o{ CART_ITEMS : "cart_id"
    CATEGORIES ||--o{ CATEGORIES : "parent_id"
    CATEGORIES ||--o{ MARKET_PRICES : "category_id"
    CATEGORIES ||--o{ PRODUCTS : "category_id"
    LISTINGS ||--o{ CART_ITEMS : "listing_id"
    LISTINGS ||--o{ ORDER_ITEMS : "listing_id"
    ORDERS ||--o{ ORDER_ITEMS : "order_id"
    ORDERS ||--o| PAYMENTS : "order_id"
    ORDER_ITEMS ||--o| REVIEWS : "order_item_id"
    PRODUCER_PROFILES ||--o{ ORDER_ITEMS : "producer_id"
    PRODUCER_PROFILES ||--o{ PRODUCTS : "producer_id"
    PRODUCER_PROFILES ||--o{ REVIEWS : "producer_id"
    PRODUCTS ||--o{ LISTINGS : "product_id"
    PRODUCTS ||--o{ PRICE_PREDICTIONS : "product_id"
    ROLES ||--o{ USERS : "role_id"
    USERS ||--o{ NOTIFICATIONS : "user_id"
    USERS ||--o{ ORDERS : "customer_id"
    USERS ||--o{ REVIEWS : "customer_id"
    USERS ||--o| CARTS : "user_id"
    USERS ||--o| PRODUCER_PROFILES : "user_id"
    CART_ITEMS {
        int cart_id FK
        int listing_id FK
        decimal quantity
        int id PK
    }
    CARTS {
        int user_id FK, UK
        int id PK
    }
    CATEGORIES {
        string name
        string slug UK
        int parent_id FK
        int id PK
    }
    LISTINGS {
        int product_id FK
        string title
        decimal price
        decimal stock_quantity
        decimal min_order_quantity
        date start_date
        date end_date
        string status
        int id PK
    }
    MARKET_PRICES {
        int category_id FK
        string product_name
        string source
        string unit
        decimal min_price
        decimal max_price
        decimal avg_price
        date price_date
        int id PK
    }
    NOTIFICATIONS {
        int user_id FK
        string kind
        string message
        string link
        bool is_read
        int id PK
    }
    ORDER_ITEMS {
        int order_id FK
        int listing_id FK
        int producer_id FK
        decimal quantity
        decimal unit_price
        int id PK
    }
    ORDERS {
        int customer_id FK
        decimal total_amount
        string status
        string shipping_address
        string note
        int id PK
    }
    PAYMENTS {
        int order_id FK, UK
        string provider
        string transaction_ref UK
        decimal amount
        string status
        datetime paid_at
        string error_message
        int id PK
    }
    PRICE_PREDICTIONS {
        int product_id FK
        string model_name
        decimal predicted_price
        date target_date
        string trend
        float confidence
        string recommendation
        text reasons
        int id PK
    }
    PRODUCER_PROFILES {
        int user_id FK, UK
        string farm_name
        string region
        text description
        string tax_number
        bool is_verified
        float reputation_score
        int review_count
        int id PK
    }
    PRODUCT_IMAGES {
        string content_type
        binary data
        int id PK
    }
    PRODUCTS {
        int producer_id FK
        int category_id FK
        string name
        string unit
        decimal stock_quantity
        text description
        bool is_organic
        string image_path
        bool is_active
        int id PK
    }
    REVIEWS {
        int order_item_id FK, UK
        int customer_id FK
        int producer_id FK
        int rating
        text comment
        bool is_visible
        int id PK
    }
    ROLES {
        string name UK
        string description
        int id PK
    }
    USERS {
        int role_id FK
        string full_name
        string email UK
        string password_hash
        string phone
        string city
        string address
        bool is_active_account
        int id PK
    }
```
<!-- ER-BITIS -->

## Tablolar

| Tablo | Modül (hafta) | Ne tutar |
|---|---|---|
| `roles`, `users` | Kimlik doğrulama (5) | Kullanıcılar ve rolleri (müşteri, üretici, yönetici); parola yalnızca özet (hash) olarak |
| `producer_profiles` | Üretici (6) | Çiftlik bilgisi; itibar önbelleği (`reputation_score`, `review_count`, Hafta 11) |
| `categories` | Ürün (6) | Kendine bağlı ağaç: Sebze → Domates |
| `products` | Ürün (6) | Üreticinin elindeki mal ve toplam stok; fotoğraf yolu `image_path` |
| `product_images` | Ürün (10, v0.10.4) | Ürün fotoğraflarının kendisi (veritabanında, çünkü Render'ın diski geçici) |
| `listings` | İlan (7) | Satışa çıkarılan kısım: fiyat, satış stoğu, en az sipariş, bitiş tarihi |
| `carts`, `cart_items` | Sepet (7) | Müşterinin sepeti |
| `orders`, `order_items` | Sipariş (7) | Sipariş ve kalemleri; kalemde fiyat **dondurulur** |
| `payments` | Ödeme (9) | Sipariş başına en fazla bir ödeme; sağlayıcının işlem numarası |
| `market_prices` | Hal fiyatı (9) | Günlük hal fiyatları (ürün, kaynak, gün benzersiz) |
| `price_predictions` | Yapay zekâ (10) | Trend tahmini, öneri, gerekçeler, kullanılan model |
| `reviews` | Değerlendirme (11) | Sipariş kalemine bağlı puan ve yorum; yönetici gizleyebilir |
| `notifications` | Bildirim (12) | Kullanıcıya bildirim, okundu bilgisi |

## Önemli tasarım kararları

- **Rol ayrı tablo:** `roles` → `users` (1-N). Yetki kontrolü `@role_required` ile rol adına göre yapılır.
- **Üretici profili ayrı tablo:** Yalnızca üreticilerin çiftlik bilgisi vardır; `users` boş sütunlarla şişmez
  (1-1, `user_id` benzersiz).
- **Ürün ≠ İlan:** Ürün üreticinin elindeki toplam malı, ilan satışa çıkarılan kısmını (fiyat, satış stoğu, tarih) tutar.
  Aynı ürün farklı fiyatlarla birden çok kez ilana çıkabilir.
- **Kategori kendine bağlı:** `parent_id` ile ağaç yapısı.
- **Sipariş kalemi fiyatı kopyalar:** `order_items.unit_price` sipariş anındaki fiyattır; ilan fiyatı sonradan değişse de
  eski sipariş ve satış raporu bozulmaz. `producer_id` da kaleme yazılır; üretici "bana gelen siparişler"i uzun JOIN
  zinciri olmadan bulur.
- **Bir siparişin en fazla bir ödemesi:** `payments.order_id` benzersiz. Çift çekime karşı her ödeme isteği bir
  `Idempotency-Key` başlığıyla gönderilir (veritabanında saklanmaz). **Kart bilgisinin hiçbir kısmı saklanmaz**;
  yalnızca sağlayıcının işlem numarası (`transaction_ref`) tutulur.
- **Değerlendirme kaleme bağlı:** `reviews.order_item_id` benzersiz. Aynı alışveriş iki kez puanlanamaz, satın almadan
  yorum yapılamaz.
- **Fotoğraf bağlantısı metinle:** `product_images` ile `products` arasında yabancı anahtar yoktur. Ürün fotoğrafa
  `products.image_path = "db/<id>"` ile bağlanır. Böylece eski sürümün disk yolları (`products/...`) ve git'teki örnek
  görseller (`demo/...`) aynı alanda çalışmaya devam eder. Silme işlemini `app/utils/uploads.py` yönetir.
- **Önbellek sütunlar:** `producer_profiles.reputation_score` ve `review_count` yorumlardan hesaplanır ve saklanır;
  her ilan kartında tüm yorumları okumamak için. `flask recompute-reputation` yeniden hesaplar.
- **Kısıtlar:** `products.stock_quantity >= 0`, `order_items.quantity > 0`, `reviews.rating BETWEEN 1 AND 5` (CHECK);
  `market_prices` (ürün, kaynak, gün) benzersiz.
