"""v1.0.1 — Tarayıcı güvenlik başlıkları (OWASP A05) ve CSP ile uyumlu şablonlar.

CSP satır içi JavaScript'i yasaklar. Bir şablona onsubmit="..." veya <script>...</script> yazılırsa tarayıcı onu
sessizce çalıştırmaz (ör. silme onayı sorulmadan ürün silinir). İkinci test bunu daha yazılırken yakalar.
"""
import re
from pathlib import Path

from app import CONTENT_SECURITY_POLICY

TEMPLATES = Path(__file__).resolve().parent.parent / "app" / "templates"
INLINE_JS = re.compile(r"""\son[a-z]+\s*=\s*["']|javascript:|<script(?![^>]*\bsrc=)[^>]*>""", re.IGNORECASE)


def test_every_response_has_security_headers(client):
    for url in ["/", "/auth/login", "/olmayan-sayfa"]:          # 404 sayfası da korunmalı
        headers = client.get(url).headers
        assert headers["Content-Security-Policy"] == CONTENT_SECURITY_POLICY
        assert headers["X-Frame-Options"] == "DENY"
        assert headers["X-Content-Type-Options"] == "nosniff"
        assert headers["Referrer-Policy"] == "strict-origin-when-cross-origin"


def test_policy_allows_only_own_site_and_bootstrap_cdn():
    assert "script-src 'self' https://cdn.jsdelivr.net;" in CONTENT_SECURITY_POLICY + ";"
    assert "'unsafe-inline'" not in CONTENT_SECURITY_POLICY.split("script-src")[1].split(";")[0]
    assert "frame-ancestors 'none'" in CONTENT_SECURITY_POLICY and "object-src 'none'" in CONTENT_SECURITY_POLICY


def test_templates_have_no_inline_javascript():
    found = [f"{path.relative_to(TEMPLATES)}: {match.group(0).strip()}"
             for path in TEMPLATES.rglob("*.html")
             for match in INLINE_JS.finditer(path.read_text(encoding="utf-8"))]
    assert not found, found


def test_delete_confirmation_uses_data_attribute(client):
    """Silme onayı artık app.js'te (data-onay); onay yine soruluyor mu?"""
    script = (TEMPLATES.parent / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert 'getAttribute("data-onay")' in script and "window.confirm" in script
    assert script.index("data-onay") < script.index("data-yukleniyor")   # onay, düğme kilidinden önce
