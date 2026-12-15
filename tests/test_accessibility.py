"""Hafta 14 — Erişilebilirlik (a11y) ve kullanılabilirlik denetimi.

Her rolle sitenin sayfalarını açar ve HTML'de yaygın erişilebilirlik hatalarını arar:
  - açıklaması (alt) olmayan resim
  - etiketi olmayan form alanı (ekran okuyucu ne yazılacağını söyleyemez)
  - adı olmayan bağlantı/düğme (yalnızca simge; aria-label yok)
  - aynı id'nin tekrarı (etiket yanlış alana bağlanır)
  - sayfada tam bir h1 başlık
Bu denetim Hafta 14'te 3 gerçek sorun buldu (arama kutuları etiketsiz, profildeki e-posta alanı etiketsiz,
ilan kartlarında her ilana çift bağlantı). Otomatik denetim her şeyi yakalamaz (renk karşıtlığı, anlamlı sıra);
ama yeni bir sayfada bu temel hatalar yapılırsa test başarısız olur.
"""
from collections import defaultdict
from html.parser import HTMLParser

import pytest

from app.models import Listing, Product
from app.services.price_service import sync_prices
from scripts.demo_data import seed_demo

VOID = {"img", "input", "br", "hr", "meta", "link", "source", "area", "col", "embed", "wbr"}


class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.problems, self.ids, self.labels_for, self.fields = [], defaultdict(int), set(), []
        self.open, self.hidden_depth, self.label_depth, self.h1 = [], 0, 0, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        hidden = a.get("aria-hidden") == "true"
        if tag not in VOID:
            self.open.append((tag, hidden))
            self.hidden_depth += hidden
        if "id" in a:
            self.ids[a["id"]] += 1
        if tag == "h1":
            self.h1 += 1
        if tag == "label":
            self.label_depth += 1
            if a.get("for"):
                self.labels_for.add(a["for"])
        if tag == "img":
            if "alt" not in a:
                self.problems.append(f"alt'sız resim: {a.get('src')}")
            for el in self.open:  # resmin alt metni içinde olduğu bağlantının adıdır
                if isinstance(el, dict):
                    el["text"] += a.get("alt", "")
        if tag in ("input", "select", "textarea") and a.get("type") not in ("hidden", "submit", "button"):
            named = a.get("aria-label") or a.get("aria-labelledby") or a.get("title") or self.label_depth
            self.fields.append((a.get("id"), bool(named), a.get("name")))
        if tag in ("a", "button") and not hidden and not self.hidden_depth:
            self.open[-1] = {"tag": tag, "text": "", "label": a.get("aria-label") or a.get("title"),
                             "href": a.get("href"), "hidden": False}

    def handle_endtag(self, tag):
        if tag == "label":
            self.label_depth -= 1
        while self.open:
            el = self.open.pop()
            el_tag = el["tag"] if isinstance(el, dict) else el[0]
            if isinstance(el, tuple):
                self.hidden_depth -= el[1]
            elif not el["text"].strip() and not el["label"]:
                self.problems.append(f"adsız {el['tag']} {el['href'] or ''}".strip())
            if el_tag == tag:
                break

    def handle_data(self, data):
        for el in self.open:
            if isinstance(el, dict):
                el["text"] += data

    def result(self):
        for field_id, named, name in self.fields:
            if not named and field_id not in self.labels_for:
                self.problems.append(f"etiketsiz alan: name={name}")
        self.problems += [f"tekrarlanan id: {k}" for k, v in self.ids.items() if v > 1]
        if self.h1 != 1:
            self.problems.append(f"h1 sayısı {self.h1} (1 olmalı)")
        return sorted(set(self.problems))


def audit(html):
    parser = Audit()
    parser.feed(html)
    return parser.result()


@pytest.fixture
def demo(app, monkeypatch):
    monkeypatch.setenv("DEMO_PASSWORD", "DemoParola123")
    seed_demo()
    sync_prices(days=20)
    return {"listing": Listing.query.first().id, "product": Product.query.first().id}


PAGES = {
    None: ["/", "/ilanlar", "/ilanlar/{listing}", "/hal-fiyatlari", "/auth/login", "/auth/register"],
    "musteri@example.com": ["/musteri/panel", "/sepet/", "/siparislerim", "/bildirimler"],
    "uretici1@example.com": ["/uretici/panel", "/uretici/urunler", "/uretici/urunler/yeni",
                             "/uretici/urunler/{product}/duzenle", "/uretici/urunler/{product}/fiyat-onerisi",
                             "/uretici/ilanlar", "/uretici/ilanlar/yeni", "/uretici/siparisler", "/uretici/profil",
                             "/uretici/rapor", "/uretici/degerlendirmeler"],
    "yonetici@example.com": ["/yonetici/panel", "/yonetici/siparisler", "/yonetici/kategoriler",
                             "/yonetici/kategoriler/yeni", "/yonetici/degerlendirmeler", "/yonetici/rapor",
                             "/yonetici/ai-gunlugu"],
}


def test_pages_have_no_basic_accessibility_errors(client, demo):
    found = {}
    for user, urls in PAGES.items():
        client.post("/auth/logout")
        if user:
            client.post("/auth/login", data={"email": user, "password": "DemoParola123"})
        for url in urls:
            response = client.get(url.format(**demo))
            assert response.status_code == 200, f"{user} {url}: HTTP {response.status_code}"
            problems = audit(response.get_data(as_text=True))
            if problems:
                found[f"{user or 'ziyaretçi'} {url}"] = problems
    assert not found, found


def test_audit_catches_known_mistakes():
    """Denetimin kendisi çalışıyor mu? (bilinen hatalı örnekler)"""
    html = ('<h1>Başlık</h1><img src="x.png"><input name="q"><a href="/x"><i class="bi bi-x"></i></a>'
            '<p id="a"></p><p id="a"></p>')
    problems = audit(html)
    assert any("alt'sız" in p for p in problems) and any("etiketsiz alan: name=q" in p for p in problems)
    assert any("adsız a /x" in p for p in problems) and "tekrarlanan id: a" in problems
    ok = ('<h1>Başlık</h1><a href="/i"><img src="y.png" alt="Domates"></a>'
          '<a href="/i" aria-hidden="true" tabindex="-1"><img src="y.png" alt=""></a>'
          '<label for="q">Ara</label><input id="q" name="q"><button aria-label="Sil"><i></i></button>')
    assert audit(ok) == []


def test_skip_link_and_current_page_marked(client, demo):
    html = client.get("/ilanlar").get_data(as_text=True)
    assert 'href="#icerik"' in html and 'id="icerik"' in html          # "İçeriğe geç"
    assert 'href="/ilanlar" aria-current="page"' in html                # bulunulan sayfa menüde işaretli
    detail = client.get(f"/ilanlar/{demo['listing']}").get_data(as_text=True)
    assert 'href="/ilanlar" aria-current="page"' in detail              # alt sayfada da "Pazar" etkin
    assert 'href="/" aria-current="page"' not in detail                 # Ana sayfa yalnızca "/" iken


def test_long_actions_lock_their_button(client, demo):
    """Ödeme ve yeniden hesaplama formları gönderilince düğme kilitlenir (çift gönderim olmasın)."""
    client.post("/auth/login", data={"email": "uretici1@example.com", "password": "DemoParola123"})
    page = client.get(f"/uretici/urunler/{demo['product']}/fiyat-onerisi").get_data(as_text=True)
    assert 'data-yukleniyor="Hesaplanıyor…"' in page and "js/app.js" in page
