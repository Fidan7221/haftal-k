"""Uygulama fabrikası (Application Factory).

create_app() her çağrıldığında yeni bir Flask uygulaması üretir.
Testlerde farklı ayarlarla (TestingConfig) uygulama kurmayı sağlar.
"""
import os
from decimal import Decimal

import click
from flask import Flask, render_template
from sqlalchemy import event
from sqlalchemy.engine import Engine

from werkzeug.middleware.proxy_fix import ProxyFix

from config import DEV_SECRET_KEY, config_by_name
from app.extensions import csrf, db, login_manager, migrate

# Hafta 8: Ara sürüm numarası (Semantic Versioning: MAJOR.MINOR.PATCH).
# 0.x.y = henüz kararlı 1.0 değil; MINOR her yeni modülde, PATCH her hata düzeltmesinde artar.
# Git etiketiyle (git tag v0.8.0) aynı tutulur; sayfanın alt bilgisinde görünür.
__version__ = "1.0.1"


@event.listens_for(Engine, "connect")  # her bağlantıda çalış
def _sqlite_foreign_keys_on(dbapi_connection, connection_record):  # bağlantı gelir
    """SQLite yabancı anahtarları kontrol etmez; bu fonksiyon kontrolü açar.

    Neden zorlandım: Sepetteki ürünü silince canlıda 500 hatası çıkıyordu,
    bilgisayarımda çıkmıyordu. Sebep: PostgreSQL kontrol ediyor, SQLite etmiyor.
    """
    import sqlite3  # SQLite modülü

    if isinstance(dbapi_connection, sqlite3.Connection):  # SQLite mi?
        cursor = dbapi_connection.cursor()  # imleç aç
        cursor.execute("PRAGMA foreign_keys = ON")  # kontrolü aç
        cursor.close()  # imleci kapat


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_by_name[config_name])

    if config_name == "production":
        # Canlıda SECRET_KEY ortam değişkeni ZORUNLU. Unutulursa uygulama hiç açılmaz;
        # herkesin bildiği geliştirme anahtarıyla yayına çıkmaktan iyidir.
        if not app.config["SECRET_KEY"] or app.config["SECRET_KEY"] == DEV_SECRET_KEY:
            raise RuntimeError("SECRET_KEY ortam değişkeni tanımlanmamış (canlı ortam).")
        # Render isteği önce kendi vekil sunucusunda karşılar; gerçek adresi ve https
        # bilgisini X-Forwarded-* başlıklarından okumak için ProxyFix kullanılır.
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    # instance/ klasörü yoksa oluştur (SQLite dosyası burada durur)
    os.makedirs(app.instance_path, exist_ok=True)

    # Eklentileri uygulamaya bağla
    db.init_app(app)
    # SQLite'ta ALTER TABLE için render_as_batch gerekli.
    # "migrations/" klasörü Hafta 4 Node.js SQL dosyalarına ait; Flask migration'ları ayrı klasörde durur.
    migrate.init_app(app, db, render_as_batch=True, directory="migrations_flask")
    login_manager.init_app(app)
    csrf.init_app(app)

    # Modelleri içe aktar: Flask-Migrate tabloları ancak böyle görür
    from app import models  # noqa: F401

    register_blueprints(app)
    register_error_handlers(app)
    register_template_filters(app)
    register_cli_commands(app)
    register_security_headers(app)

    return app


# v1.0.1: Tarayıcıya güvenlik kuralları (OWASP A05 — yanlış yapılandırma). Ayrıntı: docs/GUVENLIK_NOTU.md
# CSP: sayfa yalnızca kendi sitemizden ve Bootstrap'in geldiği CDN'den kod/stil yükleyebilir. Bir saldırgan
# sayfaya <script> sokmayı başarsa bile tarayıcı onu çalıştırmaz. style-src'deki 'unsafe-inline' yalnızca
# şablonlardaki style="..." öznitelikleri için; JavaScript'te satır içi kod (onclick, <script>...</script>) YASAK.
CDN = "https://cdn.jsdelivr.net"
CONTENT_SECURITY_POLICY = "; ".join([
    "default-src 'self'",
    f"script-src 'self' {CDN}",
    f"style-src 'self' {CDN} 'unsafe-inline'",
    f"font-src 'self' {CDN}",
    "img-src 'self' data: blob:",  # data: Bootstrap'in CSS simgeleri; blob: ürün formundaki fotoğraf önizlemesi
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",          # formlar yalnızca bizim siteye gönderilebilir
    "frame-ancestors 'none'",      # site başka bir sayfanın içine (iframe) gömülemez
])


def register_security_headers(app):
    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("Content-Security-Policy", CONTENT_SECURITY_POLICY)
        response.headers.setdefault("X-Frame-Options", "DENY")              # eski tarayıcılar için (tıklama tuzağı)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")    # dosya türünü tahmin etme
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")  # başka siteye tam adres gitmesin
        return response


def register_template_filters(app):
    @app.context_processor
    def inject_version():
        """Her şablonda {{ app_version }} kullanılabilsin (alt bilgide gösterilir)."""
        return {"app_version": __version__}

    @app.template_global()
    def product_image_url(product):
        """Ürün görselinin adresi; görsel yoksa None (şablon yer tutucu gösterir).

        db/<id>   -> veri tabanındaki fotoğraf (v0.10.4'ten itibaren yüklenenler)
        demo/...  -> git'teki örnek görsel (static/img/demo)
        products/ -> eski sürümde diske yüklenen görsel; Render'da dosya silinmiş olabilir,
                     o zaman kırık resim yerine yer tutucu gösterilir
        """
        from flask import url_for

        path = product.image_path
        if not path:
            return None
        if path.startswith("db/") and path[3:].isdigit():
            return url_for("main.product_photo", image_id=int(path[3:]))
        if path.startswith("demo/"):
            return url_for("static", filename="img/" + path)
        if os.path.isfile(os.path.join(app.config["UPLOAD_FOLDER"], path)):
            return url_for("static", filename="uploads/" + path)
        return None

    @app.template_filter("tr_time")
    def turkey_time(value, fmt="%d.%m.%Y %H:%M"):
        """Kayıtlar UTC; ekranda Türkiye saati (UTC+3) gösterilir (Hafta 12)."""
        from datetime import timezone

        from app.services.report_service import TR
        if value is None:
            return ""
        if value.tzinfo is None:  # SQLite saat dilimini saklamaz; değer UTC'dir
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(TR).strftime(fmt)

    @app.template_filter("qty")
    def format_quantity(value):
        """Miktarı Türkçe biçimde yazar: Decimal('12.50') -> '12,5', Decimal('100.00') -> '100'"""
        if value is None:
            return "0"
        text = f"{Decimal(value).quantize(Decimal('0.01')):f}"
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        return text.replace(".", ",")


def register_blueprints(app):
    from app.routes.admin_routes import admin_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.main_routes import main_bp
    from app.routes.producer_routes import producer_bp
    from app.routes.listing_routes import listing_bp
    from app.routes.cart_routes import cart_bp
    from app.routes.order_routes import order_bp
    from app.routes.price_routes import price_bp
    from app.routes.report_routes import report_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(producer_bp)  # Hafta 6
    app.register_blueprint(admin_bp)     # Hafta 6
    app.register_blueprint(listing_bp)   # Hafta 7: ilanlar
    app.register_blueprint(cart_bp)      # Hafta 7: sepet ve ödeme
    app.register_blueprint(order_bp)     # Hafta 7: siparişler
    app.register_blueprint(price_bp)     # Hafta 9-10: hal fiyatları ve satış zamanı önerisi
    app.register_blueprint(report_bp)    # Hafta 12: satış raporu ve bildirimler


def register_error_handlers(app):
    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def too_large(error):
        # MAX_CONTENT_LENGTH (5 MB) aşıldığında Flask 413 döndürür
        return render_template("errors/413.html"), 413


def register_cli_commands(app):
    """Terminalden çalıştırılacak özel komutlar."""

    @app.cli.command("seed-db")
    def seed_db():
        """Rolleri ve temel kategorileri veri tabanına ekler."""
        from scripts.seed_data import seed_all

        seed_all()
        print("Başlangıç verileri eklendi.")

    @app.cli.command("seed-demo")
    def seed_demo():
        """Canlı sunumda boş görünmesin diye KVKK uyumlu sentetik demo verisi ekler (Hafta 7)."""
        from scripts.demo_data import seed_demo as run

        print(run())

    @app.cli.command("remove-demo-listings")
    def remove_demo_listings():
        """Demo üreticilerin ilanlarını Pazar'dan kaldırır (hesaplar ve ürünler kalır)."""
        from scripts.demo_data import remove_demo_listings as run

        print(run())

    @app.cli.command("fetch-prices")
    @click.option("--days", default=30, show_default=True, help="Kaç günlük fiyat çekilsin")
    @click.option("--force", is_flag=True, help="Veri tabanında olan günleri de yeniden çek")
    def fetch_prices(days, force):
        """Hal fiyatlarını harici API'den (veya sahte servisten) çeker (Hafta 9)."""
        from app.services.price_service import sync_prices

        report = sync_prices(days=days, force=force)
        print(f"Kaynak: {report['source']} | çekilen gün: {report['days']} | yeni: {report['inserted']} | "
              f"güncellenen: {report['updated']} | zaten olan gün: {report['cached_days']} | "
              f"atlanan hatalı satır: {report['skipped_rows']}")
        for error in report["errors"]:
            print("Hata:", error)

    @app.cli.command("recompute-reputation")
    def recompute_reputation():
        """Tüm üreticilerin itibar puanını yorumlardan yeniden hesaplar (Hafta 11)."""
        from app.services.review_service import refresh_reputations

        print(f"{len(refresh_reputations())} üreticinin itibarı yeniden hesaplandı.")

    @app.cli.command("create-admin")
    @click.option("--name", prompt="Ad Soyad")
    @click.option("--email", prompt="E-posta")
    @click.password_option(prompt="Parola", confirmation_prompt="Parola (tekrar)")
    def create_admin(name, email, password):
        """Yönetici hesabı oluşturur (kayıt formundan yönetici açılamaz)."""
        from app.services.auth_service import AuthError, create_admin_user

        if len(password) < 8:
            print("Hata: Parola en az 8 karakter olmalıdır.")
            return
        try:
            create_admin_user(name, email, password)
        except AuthError as error:
            print(f"Hata: {error.message}")
        else:
            print(f"Yönetici hesabı oluşturuldu: {email}")
