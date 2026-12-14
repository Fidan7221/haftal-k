"""Hafta 13 — REGRESYON testleri: düzeltilmiş hatalar geri gelmesin.

Her test, docs/HAFTA13_TEST_HATA_AYIKLAMA.md'deki "Düzeltilen hata listesi"nde bir satıra karşılık gelir.
Diğer düzeltilmiş hataların regresyon testleri ilgili modülün test dosyasında (listede yazıyor).
"""
import os
import runpy
import sqlite3
import subprocess
import sys

from app.ai import llm_advisor

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_h10_sqlite_migrations_are_committed(tmp_path):
    """H-10 (v0.10.4): Yerel SQLite'ta `flask db upgrade` son migration'ları kaydetmiyordu.
    Neden: env.py'deki PRAGMA komutu SQLAlchemy 2'de işlem açıyor, Alembic commit etmiyordu.
    Gerçek komutu ayrı süreçte çalıştırıp veri tabanı DOSYASINA bakar (bellekteki değil)."""
    db_file = tmp_path / "goc.db"
    env = dict(os.environ, DATABASE_URL=f"sqlite:///{db_file.as_posix()}", FLASK_APP="run.py",
               FLASK_ENV="development", PYTHONIOENCODING="utf-8")
    result = subprocess.run([sys.executable, "-m", "flask", "db", "upgrade"], cwd=PROJECT, env=env,
                            capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stderr
    with sqlite3.connect(db_file) as conn:
        version = conn.execute("SELECT version_num FROM alembic_version").fetchone()
        tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert version is not None                                        # sürüm kaydı yazıldı
    assert {"product_images", "notifications", "reviews"} <= tables  # son migration'ların tabloları var


def test_h05_gunicorn_timeout_covers_ai_call():
    """H-05 (v0.10.3): Canlıda öneri sayfası 503 veriyordu: gunicorn isteği 30 sn'de kesiyordu."""
    from config import Config

    timeout = runpy.run_path(os.path.join(PROJECT, "gunicorn.conf.py"))["timeout"]
    assert timeout > Config.AI_TIMEOUT  # yapay zekâ çağrısı sunucu sınırına takılmamalı


def test_h07_gemini_timeout_is_not_retried(monkeypatch):
    """H-07 (v0.10.6): Zaman aşımına uğrayan Gemini isteği tekrar gönderiliyordu (2 x 30 sn bekleme)."""
    from app.integrations import http

    calls = []
    monkeypatch.setattr(http, "request_json", lambda *a, **kw: calls.append(kw) or {})
    llm_advisor.gemini_request("https://ornek", {}, {}, timeout=60)
    assert calls[0]["max_retries"] == 0 and calls[0]["timeout"] == 60
