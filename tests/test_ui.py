import os, sys, tempfile
os.environ["FINANCE_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from streamlit.testing.v1 import AppTest
import db

APP = os.path.join(os.path.dirname(__file__), "..", "app.py")
PAGES = ["➕ Catat Manual", "🧾 Scan Struk", "🏦 Import", "📜 Riwayat", "⬇️ Ekspor", "📈 Dashboard"]

def test_pages_and_manual():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception, at.exception
    for page in PAGES:
        at.radio[0].set_value(page).run()
        assert not at.exception, (page, at.exception)
    at.radio[0].set_value("➕ Catat Manual").run()
    at.number_input[0].set_value(12000)
    at.text_input[0].set_value("kopi")
    at.checkbox[0].check()  # utang keluarga
    at.button[0].click().run()
    assert not at.exception
    df = db.query()
    assert len(df) == 1 and df.iloc[0]["amount"] == 12000 and df.iloc[0]["tag"] == "um"
    assert db.utang_keluarga() == (12000, 1)
    ins, skip = db.add_many([{"date":"2026-11-01","type":"keluar","amount":5,"category":"Lainnya","description":"a","source":"bca"}]*2)
    assert ins == 2 and skip == 0
    ins, skip = db.add_many([{"date":"2026-11-01","type":"keluar","amount":5,"category":"Lainnya","description":"a","source":"bca"}]*2)
    assert ins == 0 and skip == 2
    for page in ["📈 Dashboard", "📜 Riwayat"]:
        at.radio[0].set_value(page).run()
        assert not at.exception, (page, at.exception)

def test_migration_old_db():
    import sqlite3
    p = os.path.join(tempfile.mkdtemp(), "old.db")
    c = sqlite3.connect(p)
    c.executescript("""CREATE TABLE transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT NOT NULL,
      type TEXT NOT NULL, amount INTEGER NOT NULL, category TEXT NOT NULL DEFAULT 'Lainnya',
      description TEXT NOT NULL DEFAULT '', source TEXT NOT NULL DEFAULT 'manual', hash TEXT UNIQUE,
      created_at TEXT NOT NULL DEFAULT (datetime('now')));
      INSERT INTO transactions(date,type,amount) VALUES ('2026-01-01','keluar',1000);""")
    c.execute("ALTER TABLE transactions ADD COLUMN pocket TEXT NOT NULL DEFAULT 'Utama'")
    c.execute("INSERT INTO transactions(date,type,amount,pocket) VALUES ('2026-01-02','keluar',500,'Orang Tua')")
    c.commit(); c.close()
    db.DB_PATH = p
    db.init_db()
    df = db.query()
    assert df.iloc[-1]["pocket"] == "Utama" and df.iloc[-1]["account"] == ""
    assert df.iloc[0]["pocket"] == "Keluarga"  # kantong lama "Orang Tua" dimigrasi


def test_dashboard_export():
    import sheet_import, export_utils, pandas as pd, io
    at = AppTest.from_file(APP, default_timeout=60).run()
    rows = [dict(date="2026-11-05", type="masuk", amount=1000000, category="Gaji", description="gaji", source="manual", account="ATM"),
            dict(date="2026-11-06", type="keluar", amount=25000, category="Makanan & Minuman", description="kopi", source="manual", account="ATM"),
            dict(date="2026-11-07", type="keluar", amount=100000, category="Transfer Internal", description="top up", source="manual", account="ATM"),
            dict(date="2026-10-06", type="keluar", amount=10000, category="Transport", description="grab", source="manual", account="Cash")]
    db.add_many(rows)
    for page in ["📈 Dashboard", "⬇️ Ekspor"]:
        at.radio[0].set_value(page).run()
        assert not at.exception, (page, at.exception)
    df = db.query(pocket="Utama")
    csv = export_utils.to_csv(df).decode("utf-8-sig")
    assert "Tanggal,Jenis,Nominal" in csv and "kopi" in csv
    x = pd.read_excel(io.BytesIO(export_utils.to_xlsx(df)), sheet_name=None)
    assert set(x) == {"Transaksi", "Ringkasan"} and len(x["Transaksi"]) >= 4
    assert "Pemasukan" in x["Ringkasan"].columns


def test_backup_restore_roundtrip():
    import tempfile
    db.DB_PATH = os.path.join(tempfile.mkdtemp(), "b.db")
    db.init_db()
    db.add_transaction("2026-01-01", "keluar", 5000, "Lainnya", "x")
    blob = db.backup_bytes()
    db.add_transaction("2026-01-02", "keluar", 7000, "Lainnya", "y")
    assert db.count_rows() == 2 and db.inspect_backup(blob) == 1
    assert db.restore_bytes(blob) == 1 and db.count_rows() == 1
    import pytest
    with pytest.raises(ValueError):
        db.inspect_backup(b"bukan database")


def test_login_gate():
    at = AppTest.from_file(APP, default_timeout=60)
    at.secrets["app_password"] = "rahasia"
    at.run()
    assert not at.exception, at.exception
    assert any("Password" in t.label for t in at.text_input) and not at.radio  # menu belum tampil
    at.text_input[0].set_value("salah")
    at.button[0].click().run()
    assert at.error and not at.radio
    at.text_input[0].set_value("rahasia")
    at.button[0].click().run()
    assert not at.exception and len(at.radio) >= 1
