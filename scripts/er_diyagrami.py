"""ER diyagramını MODELLERDEN üretir (Hafta 14).

Neden? Elle çizilen diyagram eskiyordu: Hafta 3'te çizilmiş, sonra eklenen tablolar (product_images,
notifications) yoktu ve olmayan sütunlar vardı. Artık diyagram app/models/ içindeki tanımlardan
çıkarılır; tests/test_docs.py belgedeki diyagramın modellerle AYNI olduğunu kontrol eder.

Çalıştırma:  python -m scripts.er_diyagrami            -> Mermaid kodunu ekrana yazar
             python -m scripts.er_diyagrami --yaz      -> docs/ER_DIYAGRAMI.md içindeki diyagramı günceller
"""
import os
import sys

from sqlalchemy import Boolean, Date, DateTime, Float, Integer, LargeBinary, Numeric, String, Text

from app import models  # noqa: F401  (tabloların metadata'ya kaydolması için)
from app.extensions import db

DOC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "ER_DIYAGRAMI.md")
START, END = "<!-- ER-BASLANGIC: bu blok scripts/er_diyagrami.py ile üretilir, elle düzenlemeyin -->", "<!-- ER-BITIS -->"
SKIP = {"created_at", "updated_at"}  # her tabloda var (BaseModel); diyagram kalabalık olmasın
TYPES = [(Boolean, "bool"), (Integer, "int"), (Numeric, "decimal"), (Float, "float"), (Text, "text"),
         (String, "string"), (DateTime, "datetime"), (Date, "date"), (LargeBinary, "binary")]


def _type(column):
    for sa_type, name in TYPES:
        if isinstance(column.type, sa_type):
            return name
    return column.type.__class__.__name__.lower()


def _is_unique(table, column):
    if column.unique:
        return True
    return any(len(c.columns) == 1 and column.name in c.columns
               for c in table.constraints if c.__class__.__name__ == "UniqueConstraint")


def mermaid():
    tables = sorted((t for t in db.metadata.sorted_tables if t.name != "alembic_version"), key=lambda t: t.name)
    lines = ["```mermaid", "erDiagram"]
    relations = []
    for table in tables:
        for column in table.columns:
            for fk in column.foreign_keys:
                # Benzersiz yabancı anahtar -> bire-bir (0..1), değilse bire-çok
                arrow = "||--o|" if _is_unique(table, column) else "||--o{"
                relations.append(f'    {fk.column.table.name.upper()} {arrow} {table.name.upper()} : "{column.name}"')
    lines += sorted(relations)
    for table in tables:
        lines.append(f"    {table.name.upper()} {{")
        for column in table.columns:
            if column.name in SKIP:
                continue
            keys = [k for k, ok in (("PK", column.primary_key), ("FK", bool(column.foreign_keys)),
                                    ("UK", not column.primary_key and _is_unique(table, column))) if ok]
            lines.append(f"        {_type(column)} {column.name}{(' ' + ', '.join(keys)) if keys else ''}")
        lines.append("    }")
    lines.append("```")
    return "\n".join(lines)


def table_count():
    return len([t for t in db.metadata.sorted_tables if t.name != "alembic_version"])


def block_in_doc(text):
    return text.split(START, 1)[1].split(END, 1)[0].strip()


def write_doc():
    with open(DOC, encoding="utf-8") as file:
        text = file.read()
    before, rest = text.split(START, 1)
    after = rest.split(END, 1)[1]
    with open(DOC, "w", encoding="utf-8") as file:
        file.write(f"{before}{START}\n{mermaid()}\n{END}{after}")


if __name__ == "__main__":
    if "--yaz" in sys.argv:
        write_doc()
        print(f"{DOC} güncellendi ({table_count()} tablo).")
    else:
        print(mermaid())
