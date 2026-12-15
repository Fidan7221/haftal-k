"""Hafta 15 — Final entegrasyon: TÜM modüller tek bir senaryoda.

Hafta 8'deki uçtan uca test (test_integration.py) yalnızca çekirdek modülleri (kullanıcı, ürün, ilan, sepet,
sipariş) birlikte deniyordu. Bu test, sonradan eklenen her modülü de aynı akışa bağlar ve her adımda
bir modülün çıktısının diğerinin girdisi olduğunu doğrular:

  Yönetici kategori açar (H6) → üretici o kategoride fotoğraflı ürün ve ilan açar (H6-7)
  → yönetici hal fiyatlarını çeker (H9) → üretici fiyat önerisini görür (H10)
  → müşteri sepet + sipariş + kartla ödeme (H7, H9) → üreticiye bildirim (H12)
  → kargo ve teslim, müşteriye bildirim (H7, H12) → müşteri değerlendirir, itibar değişir (H11)
  → satış raporu ve CSV ödenen tutarı gösterir (H12) → yönetici yorumu gizler, itibar geri döner (H11)
  → yapay zekâ günlüğü ve panel (H8, H10)

Gerçek bir kullanıcı gibi yalnızca HTTP istekleriyle ilerler (veri tabanına doğrudan yazmaz).
Demo senaryosunun (docs/DEMO_SENARYOSU.md) otomatik hâlidir.
"""
import io
from decimal import Decimal

from app.extensions import db
from app.models import (
    Category, MarketPrice, Notification, NotificationKind, Order, OrderStatus, PaymentStatus,
    PricePrediction, Product, ProductImage, Review,
)
from app.repositories.user_repository import UserRepository
from app.services import price_service
from app.services.auth_service import create_admin_user
from tests.test_integration import ADDRESS, TEST_CARD, login, logout, open_listing_via_form, register

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
ADMIN, PRODUCER, CUSTOMER = "yonetici@example.com", "uretici@example.com", "musteri@example.com"


def text(response):
    return response.get_data(as_text=True)


def notifications_of(email):
    user = UserRepository.get_by_email(email)
    return {n.kind for n in Notification.query.filter_by(user_id=user.id)}


def test_all_modules_work_together(client, monkeypatch):
    monkeypatch.setattr(price_service, "_last_manual_sync", None)   # önceki testlerin hız sınırı etkilemesin
    create_admin_user("Yönetici", ADMIN, "Yonetici123")

    # 1) Yönetici yeni kategori açar (Hafta 6)
    login(client, ADMIN, "Yonetici123")
    client.post("/yonetici/kategoriler/yeni", data={"name": "Yöresel Sebzeler", "slug": ""})
    category = Category.query.filter_by(name="Yöresel Sebzeler").one()
    logout(client)

    # 2) Üretici kayıt olur, bu kategoride fotoğraflı ürün ve ilan açar (Hafta 5-7)
    register(client, PRODUCER, "producer", farm_name="Final Çiftliği")
    login(client, PRODUCER)
    client.post("/uretici/urunler/yeni", content_type="multipart/form-data", data={
        "name": "Salkım Domates", "category_id": str(category.id), "unit": "kg", "stock_quantity": "100",
        "description": "Sentetik test ürünü", "is_active": "y", "image": (io.BytesIO(PNG), "domates.png"),
    })
    product = Product.query.filter_by(name="Salkım Domates").one()
    assert product.category_id == category.id
    assert db.session.get(ProductImage, int(product.image_path[3:])).data == PNG   # fotoğraf veri tabanında
    listing = open_listing_via_form(client, product, price="40", stock="20")
    logout(client)
    assert "Salkım Domates" in text(client.get(f"/ilanlar?kategori={category.slug}"))   # vitrinde, kategoriyle

    # 3) Yönetici hal fiyatlarını çeker (Hafta 9, sahte fiyat servisi)
    login(client, ADMIN, "Yonetici123")
    assert "Fiyat güncelleme" in text(client.post("/yonetici/fiyatlar/guncelle", follow_redirects=True))
    assert MarketPrice.query.count() > 0
    logout(client)

    # 4) Üretici ürünü için fiyat önerisi alır: hal fiyatı → trend → öneri (Hafta 10; testte yapay zekâ kapalı)
    login(client, PRODUCER)
    page = text(client.get(f"/uretici/urunler/{product.id}/fiyat-onerisi"))
    assert "Kural tabanlı öneri" in page and "<polyline" in page
    assert PricePrediction.query.filter_by(product_id=product.id).count() == 1
    logout(client)

    # 5) Müşteri sepete ekler, sipariş verir, kartla öder (Hafta 7, 9)
    register(client, CUSTOMER, "customer")
    login(client, CUSTOMER)
    client.post(f"/sepet/ekle/{listing.id}", data={"quantity": "5"})
    assert "Siparişiniz oluşturuldu" in text(
        client.post("/sepet/odeme", data={"shipping_address": ADDRESS, "note": ""}, follow_redirects=True))
    order = Order.query.one()
    client.post(f"/siparislerim/{order.id}/odeme", data=TEST_CARD)
    db.session.refresh(order)
    assert order.status == OrderStatus.PAID and order.payment.status == PaymentStatus.SUCCESS
    assert order.total_amount == Decimal("200.00")                       # 5 x 40
    logout(client)
    assert NotificationKind.ORDER_PAID in notifications_of(PRODUCER)    # (Hafta 12)

    # 6) Üretici kargolar → müşteri teslim alır; her adım karşı tarafa bildirim
    login(client, PRODUCER)
    client.post(f"/siparis/{order.id}/durum", data={"new_status": OrderStatus.SHIPPED})
    logout(client)
    login(client, CUSTOMER)
    client.post(f"/siparis/{order.id}/durum", data={"new_status": OrderStatus.DELIVERED})
    db.session.refresh(order)
    assert order.status == OrderStatus.DELIVERED
    assert {NotificationKind.ORDER_SHIPPED, NotificationKind.ORDER_DELIVERED} <= notifications_of(CUSTOMER)

    # 7) Müşteri değerlendirir → üreticinin itibarı oluşur (Hafta 11)
    item = order.items[0]
    client.post(f"/siparislerim/{order.id}/kalem/{item.id}/degerlendir",
                data={"rating": "5", "comment": "Taze ve lezzetliydi, teşekkürler."})
    producer = UserRepository.get_by_email(PRODUCER).producer_profile
    db.session.refresh(producer)
    assert producer.review_count == 1 and producer.reputation_score > 0
    logout(client)
    assert NotificationKind.REVIEW in notifications_of(PRODUCER)
    assert "Taze ve lezzetliydi" in text(client.get(f"/ilanlar/{listing.id}"))   # ziyaretçi yorumu görür

    # 8) Üretici raporunda satış görünür, CSV'si iner (Hafta 12)
    login(client, PRODUCER)
    assert "200,00 TL" in text(client.get("/uretici/rapor?gun=7"))
    rows = text(client.get("/uretici/rapor.csv?gun=7")).lstrip("\ufeff").strip().splitlines()
    assert len(rows) == 2 and ";Evet;" in rows[1] and "Salkım Domates" in rows[1] and ";200,00" in rows[1]
    assert "Taze ve lezzetliydi" in text(client.get("/uretici/degerlendirmeler"))
    logout(client)

    # 9) Yönetici: platform raporu, yorumu gizler (itibar yeniden hesaplanır), yapay zekâ günlüğü, panel
    login(client, ADMIN, "Yonetici123")
    assert "200,00 TL" in text(client.get("/yonetici/rapor?gun=7"))
    review = Review.query.one()
    client.post(f"/yonetici/degerlendirmeler/{review.id}/gorunurluk")
    db.session.refresh(producer)
    assert review.is_visible is False and producer.review_count == 0
    assert client.get("/yonetici/ai-gunlugu").status_code == 200
    panel = text(client.get("/yonetici/panel"))
    assert 'data-test="user-total">3<' in panel and 'data-test="order-total">1<' in panel
    logout(client)
    assert "Taze ve lezzetliydi" not in text(client.get(f"/ilanlar/{listing.id}"))

    # Stok iki yerde de doğru: ilan 20-5, depo 100-5
    db.session.refresh(listing)
    db.session.refresh(product)
    assert listing.stock_quantity == Decimal("15") and product.stock_quantity == Decimal("95")
