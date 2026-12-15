"""Hafta 14 — Dokümantasyon güncel mi? (belgeler koddan geri kalırsa bu testler başarısız olur)

Ders planındaki sık hata: "Eksik/eski README", "Dokümantasyonu son güne bırakmak". Belgeyi elle güncel tutmak
unutulur (Hafta 3'teki ER diyagramı 11 hafta eskimişti). Bu testler belge ile kodu karşılaştırır.
"""
import os
import re

import pytest

from scripts import er_diyagrami

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as file:
        return file.read()


def test_er_diagram_matches_models():
    """docs/ER_DIYAGRAMI.md içindeki diyagram modellerden üretilenle aynı olmalı.
    Başarısızsa: python -m scripts.er_diyagrami --yaz"""
    assert er_diyagrami.block_in_doc(read("docs/ER_DIYAGRAMI.md")) == er_diyagrami.mermaid()
    assert f"**{er_diyagrami.table_count()} tablo**" in read("docs/ER_DIYAGRAMI.md")


def test_every_route_is_documented(app):
    api = read("docs/API.md")
    rules = sorted({r.rule for r in app.url_map.iter_rules() if r.endpoint != "static"})
    missing = [rule for rule in rules if f"`{rule}`" not in api]
    assert not missing, f"docs/API.md'de olmayan adresler: {missing}"


def _env_vars_in_code():
    names = set()
    for folder in ("app", "scripts"):
        for base, _, files in os.walk(os.path.join(ROOT, folder)):
            for name in files:
                if name.endswith(".py"):
                    names |= set(re.findall(r'(?:environ\.get|_env_bool)\(\s*"([A-Z_]+)"', read(os.path.join(base, name))))
    names |= set(re.findall(r'(?:environ\.get|_env_bool)\(\s*"([A-Z_]+)"', read("config.py")))
    return names | {"FLASK_APP"}


def test_every_env_var_is_documented():
    names = _env_vars_in_code()
    assert {"SECRET_KEY", "DATABASE_URL", "GEMINI_API_KEY"} <= names  # tarayıcı gerçekten buluyor mu
    readme, example = read("README.md"), read(".env.example")
    assert not [n for n in names if f"`{n}`" not in readme], "README'de eksik ortam değişkeni"
    assert not [n for n in names if f"\n{n}=" not in "\n" + example], ".env.example'da eksik ortam değişkeni"


def test_env_example_has_no_real_secrets():
    """Şablonda gerçek değer olmamalı: anahtar ve parola satırları boş ya da açıkça yer tutucu."""
    for line in read(".env.example").splitlines():
        if "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            if any(word in key for word in ("KEY", "PASSWORD", "SECRET", "DATABASE_URL")):
                assert value in ("", "buraya-uzun-rastgele-bir-anahtar-yazin"), f"{key} dolu olmamalı"


def test_every_cli_command_is_documented(app):
    readme = read("README.md")
    commands = sorted(app.cli.list_commands(None))
    assert not [c for c in commands if f"flask {c}" not in readme], "README'de eksik flask komutu"


@pytest.mark.parametrize("path", ["README.md", "docs/MIMARI.md", "docs/ER_DIYAGRAMI.md", "docs/API.md",
                                  "docs/CANLI_YAYIN.md", "docs/HAFTA14_DOKUMANTASYON_DAGITIM.md",
                                  "docs/HAFTA15_FINAL_SAVUNMA.md", "docs/DEMO_SENARYOSU.md"])
def test_relative_links_point_to_existing_files(path):
    """Belgedeki [metin](dosya) bağlantıları kırık olmasın (dosya taşınınca eskiyen bağlantı)."""
    base = os.path.dirname(os.path.join(ROOT, path))
    broken = []
    for target in re.findall(r"\]\(([^)\s]+)\)", read(path)):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        file_part = target.split("#", 1)[0]
        if not os.path.exists(os.path.normpath(os.path.join(base, file_part))):
            broken.append(target)
    assert not broken, f"{path} içinde kırık bağlantılar: {broken}"
