"""Hafta 13 — Kritik iş kuralları için BİRİM testleri ve SINIR DURUMLARI.

Birim testi: tek bir fonksiyonu/kuralı, HTTP isteği olmadan, doğrudan servis katmanında dener.
Kayıtlar modellerle doğrudan oluşturulur (kayıt formu, giriş, sepet sayfası kullanılmaz) -> hızlı ve
hata çıktığında sebebi tek yerdedir.

Neden gerekli? Formlar hatalı girdiyi servise ulaşmadan durdurur; bu yüzden entegrasyon testleri
servis katmanındaki kontrolleri hiç çalıştırmıyordu (kapsam raporu: listing_service %80). Projenin kuralı
"form atlanabilir, servis tekrar kontrol eder" olduğuna göre servisin kontrolleri ayrıca test edilmeli.

Sınır durumu (edge case): kuralın tam eşiğindeki değer. Örn. "en az 10 karakter" kuralında 9 ve 10;
"30 gün içinde" kuralında 30. gün ve 30. günden 1 saniye sonrası. Hatalar en çok eşiklerde çıkar.
"""
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.extensions import db
from app.models import (
    Cart, CartItem, Category, Listing, ListingStatus, Order, OrderItem, OrderStatus, ProducerProfile,
    Product, Role, RoleName, User,
)
from app.repositories.listing_repository import ListingRepository
from app.services import cart_service, listing_service, order_service, review_service
from app.services.errors import ServiceError
from app.services.login_limiter import LoginAttemptLimiter
from app.services.order_service import ADMIN, CUSTOMER, PRODUCER, TRANSITIONS

D = Decimal


# --- Kayıtları doğrudan oluşturan yardımcılar -------------------------------------------------

def make_user(email, role):
    role = Role.query.filter_by(name=role).one()  # sorgu ÖNCE: yarım kalmış nesne varken sorgu çalışmasın
    user = User(email=email, full_name="Birim Test", role=role)
    user.set_password("Parola123")
    db.session.add(user)
    return user


@pytest.fixture
def world(app):
    """Bir üretici (ürün + ilan), bir müşteri, bir başka müşteri."""
    category = Category.query.filter_by(slug="domates").one()
    producer = make_user("uretici@birim.test", RoleName.PRODUCER)
    customer = make_user("musteri@birim.test", RoleName.CUSTOMER)
    other = make_user("baska@birim.test", RoleName.CUSTOMER)
    profile = ProducerProfile(user=producer, farm_name="Birim Çiftliği", region="Bingöl")
    product = Product(producer=profile, category=category, name="Domates", unit="kg", stock_quantity=D("100"))
    listing = Listing(product=product, title="Domates", price=D("20"), stock_quantity=D("40"),
                      min_order_quantity=D("2"), status=ListingStatus.ACTIVE)
    db.session.add_all([profile, product, listing])
    db.session.commit()
    return {"producer": producer, "profile": profile, "product": product, "listing": listing,
            "customer": customer, "other": other}


def cart_with(customer, listing, quantity):
    cart = Cart(user=customer)
    db.session.add_all([cart, CartItem(cart=cart, listing=listing, quantity=D(quantity))])
    db.session.commit()
    return cart


# --- 1) Sipariş durum makinesi (tüm geçiş tablosu) ------------------------------------------------

def test_terminal_states_have_no_transitions():
    assert TRANSITIONS[OrderStatus.DELIVERED] == {} and TRANSITIONS[OrderStatus.CANCELLED] == {}


def test_every_status_is_in_the_table():
    assert set(TRANSITIONS) == set(OrderStatus.ALL)


@pytest.mark.parametrize("current, new, role, allowed", [
    (OrderStatus.PENDING, OrderStatus.CANCELLED, CUSTOMER, True),
    (OrderStatus.PAID, OrderStatus.SHIPPED, PRODUCER, True),
    (OrderStatus.PAID, OrderStatus.SHIPPED, CUSTOMER, False),    # müşteri kendi siparişini "kargoladım" diyemez
    (OrderStatus.SHIPPED, OrderStatus.CANCELLED, ADMIN, False),  # kargodaki sipariş iptal edilemez
    (OrderStatus.SHIPPED, OrderStatus.DELIVERED, CUSTOMER, True),
    (OrderStatus.DELIVERED, OrderStatus.PENDING, ADMIN, False),  # son durumdan geri dönülmez
    (OrderStatus.CANCELLED, OrderStatus.PAID, ADMIN, False),
    (OrderStatus.PENDING, OrderStatus.SHIPPED, PRODUCER, False), # ödenmeden kargo yok
])
def test_transition_table(current, new, role, allowed):
    assert (role in TRANSITIONS[current].get(new, set())) is allowed


def test_unrelated_user_cannot_change_status(world):
    profile_id = world["profile"].id
    order = Order(customer=world["customer"], shipping_address="Adres en az on karakter",
                  status=OrderStatus.PENDING, total_amount=D("40"))
    db.session.add(order)
    order.items.append(OrderItem(listing=world["listing"], producer_id=profile_id,
                                 quantity=D("2"), unit_price=D("20")))
    db.session.commit()
    with pytest.raises(ServiceError, match="yetkiniz yok"):
        order_service.change_status(world["other"], order, OrderStatus.CANCELLED)
    assert order.status == OrderStatus.PENDING


# --- 2) İlan doğrulaması (servis katmanı; form atlanmış gibi) ------------------------------------------

@pytest.mark.parametrize("price, stock, min_order, field", [
    (D("0"), D("10"), D("1"), "price"),
    (D("-5"), D("10"), D("1"), "price"),
    (None, D("10"), D("1"), "price"),
    (D("10"), D("0"), D("1"), "stock_quantity"),
    (D("10"), D("10"), D("0"), "min_order_quantity"),
    (D("10"), D("5"), D("6"), "min_order_quantity"),      # en az sipariş > satışa ayrılan
    (D("10"), D("61"), D("1"), "stock_quantity"),         # depoda boşta 60 var (100 - 40)
])
def test_listing_validation_rejects(world, price, stock, min_order, field):
    with pytest.raises(ServiceError) as info:
        listing_service.create_listing(world["profile"], world["product"].id, "Yeni", price, stock, min_order)
    assert info.value.field == field


def test_listing_boundaries_accepted(world):
    # Sınırda: en az sipariş = satışa ayrılan; miktar = depoda boşta kalanın tamamı (60); bitiş = bugün
    listing = listing_service.create_listing(world["profile"], world["product"].id, "", D("10"), D("60"),
                                             D("60"), end_date=date.today())
    assert listing.title == "Domates"  # başlık boşsa ürün adı


def test_listing_end_date_yesterday_rejected(world):
    with pytest.raises(ServiceError, match="geçmişte"):
        listing_service.create_listing(world["profile"], world["product"].id, "", D("10"), D("5"), D("1"),
                                       end_date=date.today() - timedelta(days=1))


def test_whole_number_units(world):
    world["product"].unit = "adet"
    db.session.commit()
    with pytest.raises(ServiceError, match="tam sayı"):
        listing_service.create_listing(world["profile"], world["product"].id, "", D("10"), D("2.5"), D("1"))


def test_update_listing_keeps_old_order_price_and_reactivates_sold_out(world):
    listing, profile_id = world["listing"], world["profile"].id
    order = Order(customer=world["customer"], shipping_address="Adres en az on karakter",
                  status=OrderStatus.PAID, total_amount=D("40"))
    db.session.add(order)
    item = OrderItem(listing_id=listing.id, producer_id=profile_id, quantity=D("2"), unit_price=listing.price)
    order.items.append(item)
    listing.status = ListingStatus.SOLD_OUT
    db.session.commit()

    listing_service.update_listing(listing, "Domates", D("35"), D("50"), D("2"))
    assert listing.price == D("35") and item.unit_price == D("20")  # eski siparişin fiyatı değişmedi
    assert listing.status == ListingStatus.ACTIVE                    # stok eklendi, tekrar satışta


def test_update_listing_counts_free_stock_without_itself(world):
    # Depo 100; bu ilan 40 ayırmış. Kendisi hariç boşta 100 -> 100'e çıkabilir, 101'e çıkamaz
    listing_service.update_listing(world["listing"], "", D("20"), D("100"), D("2"))
    with pytest.raises(ServiceError, match="en fazla 100"):
        listing_service.update_listing(world["listing"], "", D("20"), D("101"), D("2"))


@pytest.mark.parametrize("setup, message", [
    ("archived", "satışa kapalı"),
    ("expired", "bitiş tarihi geçmiş"),
    ("no_stock", "yeterli stok yok"),
])
def test_reopen_listing_rules(world, setup, message):
    listing = world["listing"]
    listing.status = ListingStatus.CLOSED
    if setup == "archived":
        world["product"].is_active = False
    elif setup == "expired":
        listing.end_date = date.today() - timedelta(days=1)
    else:
        world["product"].stock_quantity = D("10")  # ilan 40 istiyor, depoda 10 var
    db.session.commit()
    with pytest.raises(ServiceError, match=message):
        listing_service.reopen_listing(listing)
    assert listing.status == ListingStatus.CLOSED


# --- 3) Sepet kuralları ------------------------------------------------------------------------------

@pytest.mark.parametrize("quantity, ok", [
    ("1.99", False),   # en az 2
    ("2", True),       # tam sınır: en az sipariş
    ("40", True),      # tam sınır: stokun tamamı
    ("40.01", False),  # stoktan 0,01 fazla
    ("0", False), ("-3", False),
])
def test_add_to_cart_quantity_boundaries(world, quantity, ok):
    if ok:
        assert cart_service.add_to_cart(world["customer"], world["listing"], D(quantity)).quantity == D(quantity)
    else:
        with pytest.raises(ServiceError):
            cart_service.add_to_cart(world["customer"], world["listing"], D(quantity))


def test_adding_twice_is_checked_against_stock(world):
    cart_service.add_to_cart(world["customer"], world["listing"], D("30"))
    with pytest.raises(ServiceError, match="Stokta yalnızca 40"):
        cart_service.add_to_cart(world["customer"], world["listing"], D("11"))  # 30 + 11 > 40


def test_cannot_buy_own_listing(world):
    with pytest.raises(ServiceError, match="Kendi ilanınızı"):
        cart_service.add_to_cart(world["producer"], world["listing"], D("2"))


def test_cannot_add_unavailable_listing(world):
    world["listing"].status = ListingStatus.CLOSED
    db.session.commit()
    with pytest.raises(ServiceError, match="satışta değil"):
        cart_service.add_to_cart(world["customer"], world["listing"], D("2"))


def test_update_cart_item(world):
    item = cart_service.add_to_cart(world["customer"], world["listing"], D("2"))
    with pytest.raises(ServiceError):
        cart_service.update_item(item, D("41"))
    cart_service.update_item(item, D("0"))  # 0 = sepetten çıkar
    assert CartItem.query.count() == 0


# --- 4) Sepetten siparişe (checkout) ------------------------------------------------------------------

def test_checkout_empty_cart(world):
    with pytest.raises(ServiceError, match="boş"):
        order_service.checkout(world["customer"], "Yeterince uzun bir adres")


@pytest.mark.parametrize("address, ok", [("123456789", False), ("1234567890", True), ("   12345678   ", False)])
def test_checkout_address_boundary(world, address, ok):
    cart_with(world["customer"], world["listing"], "2")
    if ok:
        assert len(order_service.checkout(world["customer"], address)) == 1
    else:
        with pytest.raises(ServiceError, match="en az 10"):
            order_service.checkout(world["customer"], address)


def test_checkout_race_condition_rolls_everything_back(world, monkeypatch):
    """İki müşteri aynı anda son ürünü alırsa: ilan stoğu düştü ama depo stoğu düşmedi (başkası aldı).
    Beklenen: HİÇBİR ŞEY kalıcı olmaz (sipariş yok, ilan stoğu eski hâlinde, sepet duruyor)."""
    cart_with(world["customer"], world["listing"], "5")
    monkeypatch.setattr(ListingRepository, "decrease_product_stock", staticmethod(lambda product_id, q: 0))
    with pytest.raises(ServiceError, match="az önce tükendi"):
        order_service.checkout(world["customer"], "Yeterince uzun bir adres")
    db.session.expire_all()
    assert Order.query.count() == 0
    assert db.session.get(Listing, world["listing"].id).stock_quantity == D("40")
    assert CartItem.query.count() == 1


def test_checkout_freezes_price_and_marks_sold_out(world):
    cart_with(world["customer"], world["listing"], "40")  # stokun tamamı
    [order] = order_service.checkout(world["customer"], "Yeterince uzun bir adres")
    assert order.total_amount == D("800") and order.items[0].unit_price == D("20")
    assert world["listing"].status == ListingStatus.SOLD_OUT and world["listing"].stock_quantity == 0
    assert world["product"].stock_quantity == D("60")


# --- 5) Değerlendirme kurallarının eşikleri -------------------------------------------------------------

def _delivered_item(world, delivered_ago):
    profile_id = world["profile"].id
    order = Order(customer=world["customer"], shipping_address="Adres en az on karakter",
                  status=OrderStatus.DELIVERED, total_amount=D("40"))
    db.session.add(order)
    item = OrderItem(listing=world["listing"], producer_id=profile_id, quantity=D("2"), unit_price=D("20"))
    order.items.append(item)
    db.session.commit()
    order.updated_at = datetime.now(timezone.utc) - delivered_ago
    db.session.commit()
    return item


def test_review_window_last_day_allowed(world):
    item = _delivered_item(world, timedelta(days=30) - timedelta(minutes=1))
    assert review_service.review_problem(world["customer"], item) is None


def test_review_window_just_after_rejected(world):
    item = _delivered_item(world, timedelta(days=30, seconds=1))
    assert "süresi doldu" in review_service.review_problem(world["customer"], item)


# Gerçek cümle: "aaaa..." gibi bir örnek "aynı karakteri tekrarlama" kuralına da takılır ve
# uzunluk sınırını değil başka bir kuralı denemiş olur (bu testin ilk sürümündeki hata buydu).
@pytest.mark.parametrize("comment, ok", [("Ürün ezik geld", False), ("Ürün ezik geldi", True)])  # 14 / 15
def test_low_rating_comment_length_boundary(comment, ok):
    assert (review_service.content_problem(comment, 2) is None) is ok


@pytest.mark.parametrize("rating", [1, 5])
def test_rating_extremes_accepted(world, rating):
    item = _delivered_item(world, timedelta(days=1))
    review = review_service.create_review(world["customer"], item, rating, "Gayet açıklayıcı bir yorum yazdım.")
    assert review.rating == rating


# --- 6) Hatalı giriş sınırı (saat taklit edilerek) ------------------------------------------------------

def test_login_limiter_threshold_and_expiry():
    now = [1000.0]
    limiter = LoginAttemptLimiter(max_attempts=5, lockout_seconds=300, clock=lambda: now[0])
    for _ in range(4):
        limiter.register_failure("a@b.c")
    assert not limiter.is_locked("a@b.c")           # 4. hatada kilit yok
    limiter.register_failure("a@b.c")
    assert limiter.is_locked("a@b.c")               # 5. hatada kilit
    now[0] += 299
    assert limiter.is_locked("a@b.c")               # 299. saniyede hâlâ kilitli
    now[0] += 1
    assert not limiter.is_locked("a@b.c")           # 300. saniyede açıldı
    limiter.register_failure("a@b.c")
    assert not limiter.is_locked("a@b.c")           # sayaç sıfırdan başladı
