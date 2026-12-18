"""SQLite layer. Satu tabel: transactions."""
import hashlib
import os
import shutil
import sqlite3
import tempfile
from contextlib import contextmanager

import pandas as pd

DB_PATH = os.environ.get(
    "FINANCE_DB",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "finance.db"),
)

TYPES = ["keluar", "masuk"]
ACCOUNTS = ["ATM", "S Pay", "Cash", "Dana", "Lupa"]          # kolom "Sumber" di sheet lama
POCKETS = ["Utama", "Tabungan", "Keluarga"]                   # Utama = keuangan harian
TRANSFER_CAT = "Transfer Internal"                            # tidak dihitung masuk/keluar
CATEGORIES_OUT = [
    "Makanan & Minuman", "Transport", "Belanja", "Tagihan", "Hiburan",
    "Kesehatan", "Pendidikan", "Transfer Keluar", "Admin Bank", TRANSFER_CAT, "Lainnya",
]
CATEGORIES_IN = ["Gaji", "Transfer Masuk", "Top Up", "Cashback/Refund", "Bunga", TRANSFER_CAT, "Lainnya"]
ALL_CATEGORIES = list(dict.fromkeys(CATEGORIES_OUT + CATEGORIES_IN))

SCHEMA = """
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,              -- YYYY-MM-DD
    type TEXT NOT NULL CHECK (type IN ('keluar','masuk')),
    amount INTEGER NOT NULL CHECK (amount >= 0),   -- rupiah
    category TEXT NOT NULL DEFAULT 'Lainnya',
    description TEXT NOT NULL DEFAULT '',
    source TEXT NOT NULL DEFAULT 'manual',          -- manual|struk|bca|shopeepay|sheet
    hash TEXT UNIQUE,                               -- dedupe import
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    account TEXT NOT NULL DEFAULT '',               -- sumber dana: ATM, S Pay, Cash, Dana, Lupa
    pocket TEXT NOT NULL DEFAULT 'Utama',           -- Utama | Tabungan | Keluarga
    tag TEXT NOT NULL DEFAULT '',                   -- um (utang keluarga), d, u:nama, b:nama
    lunas INTEGER NOT NULL DEFAULT 0                -- 1 = sudah lunas (tanda "v")
);
CREATE INDEX IF NOT EXISTS idx_tx_date ON transactions(date);
"""

_NEW_COLS = {
    "account": "TEXT NOT NULL DEFAULT ''",
    "pocket": "TEXT NOT NULL DEFAULT 'Utama'",
    "tag": "TEXT NOT NULL DEFAULT ''",
    "lunas": "INTEGER NOT NULL DEFAULT 0",
}
COLS = "id,date,type,amount,category,description,source,account,pocket,tag,lunas"


@contextmanager
def conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init_db():
    with conn() as c:
        c.executescript(SCHEMA)
        have = {r["name"] for r in c.execute("PRAGMA table_info(transactions)")}
        for col, ddl in _NEW_COLS.items():  # migrasi DB lama
            if col not in have:
                c.execute(f"ALTER TABLE transactions ADD COLUMN {col} {ddl}")
        c.execute("UPDATE transactions SET pocket='Keluarga' WHERE pocket='Orang Tua'")  # nama kantong lama


def _row_hash(r, n):
    base = (f"{r['date']}|{r['type']}|{int(r['amount'])}|{r['description']}|{r['source']}|"
            f"{r.get('account','')}|{r.get('pocket','Utama')}#{n}")
    return hashlib.sha1(base.encode()).hexdigest()


def add_transaction(date, type_, amount, category, description="", source="manual",
                    account="", pocket="Utama", tag="", lunas=0):
    with conn() as c:
        c.execute(
            "INSERT INTO transactions(date,type,amount,category,description,source,account,pocket,tag,lunas)"
            " VALUES (?,?,?,?,?,?,?,?,?,?)",
            (str(date), type_, int(amount), category, description.strip(), source,
             account, pocket, tag, int(bool(lunas))),
        )


def add_many(rows):
    """rows: list[dict]. Dedupe lewat hash -> import ulang file sama aman. Return (masuk, dilewati)."""
    seen, ins, skip = {}, 0, 0
    with conn() as c:
        for r in rows:
            r = dict(r)
            r["date"] = str(r["date"])
            r.setdefault("account", "")
            r.setdefault("pocket", "Utama")
            key = (r["date"], r["type"], int(r["amount"]), r["description"], r["source"],
                   r["account"], r["pocket"])
            seen[key] = seen.get(key, 0) + 1
            h = _row_hash(r, seen[key])
            cur = c.execute(
                "INSERT OR IGNORE INTO transactions"
                "(date,type,amount,category,description,source,hash,account,pocket,tag,lunas)"
                " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (r["date"], r["type"], int(r["amount"]), r.get("category", "Lainnya"),
                 r["description"], r["source"], h, r["account"], r["pocket"],
                 r.get("tag", "") or "", int(bool(r.get("lunas", 0)))),
            )
            if cur.rowcount:
                ins += 1
            else:
                skip += 1
    return ins, skip


def query(start=None, end=None, type_=None, source=None, pocket=None):
    sql, args = f"SELECT {COLS} FROM transactions WHERE 1=1", []
    if start:
        sql += " AND date >= ?"; args.append(str(start))
    if end:
        sql += " AND date <= ?"; args.append(str(end))
    if type_:
        sql += " AND type = ?"; args.append(type_)
    if source:
        sql += " AND source = ?"; args.append(source)
    if pocket:
        sql += " AND pocket = ?"; args.append(pocket)
    sql += " ORDER BY date DESC, id DESC"
    with conn() as c:
        df = pd.read_sql_query(sql, c, params=args)
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"]).dt.date
    df["lunas"] = df["lunas"].astype(bool)
    return df


def apply_edits(df_edited):
    """df_edited kolom: id,date,type,amount,category,description,account,pocket,tag,lunas,hapus."""
    n_upd = n_del = 0
    with conn() as c:
        for _, r in df_edited.iterrows():
            if r.get("hapus"):
                c.execute("DELETE FROM transactions WHERE id=?", (int(r["id"]),))
                n_del += 1
            else:
                c.execute(
                    "UPDATE transactions SET date=?,type=?,amount=?,category=?,description=?,"
                    "account=?,pocket=?,tag=?,lunas=? WHERE id=?",
                    (str(r["date"]), r["type"], int(r["amount"]), r["category"],
                     str(r["description"] or ""), str(r["account"] or ""), str(r["pocket"] or "Utama"),
                     str(r["tag"] or ""), int(bool(r["lunas"])), int(r["id"])),
                )
                n_upd += 1
    return n_upd, n_del


def utang_keluarga():
    """Total pengeluaran bertanda um yang belum lunas (tanpa 'v')."""
    with conn() as c:
        r = c.execute(
            "SELECT COALESCE(SUM(amount),0) s, COUNT(*) n FROM transactions "
            "WHERE type='keluar' AND lunas=0 AND (tag='um' OR tag LIKE 'um,%' OR tag LIKE '%,um' OR tag LIKE '%,um,%')"
        ).fetchone()
    return int(r["s"]), int(r["n"])


def pocket_balance(pocket):
    with conn() as c:
        r = c.execute(
            "SELECT COALESCE(SUM(CASE WHEN type='masuk' THEN amount ELSE -amount END),0) b "
            "FROM transactions WHERE pocket=?", (pocket,)
        ).fetchone()
    return int(r["b"])


def count_rows():
    with conn() as c:
        return int(c.execute("SELECT COUNT(*) FROM transactions").fetchone()[0])


def backup_bytes():
    """Salinan konsisten seluruh database (untuk diunduh)."""
    fd, tmp = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        with conn() as c:
            dst = sqlite3.connect(tmp)
            c.backup(dst)
            dst.close()
        with open(tmp, "rb") as fh:
            return fh.read()
    finally:
        os.remove(tmp)


def inspect_backup(data: bytes):
    """Jumlah transaksi di file backup; ValueError bila bukan database yang valid."""
    fd, tmp = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        with open(tmp, "wb") as fh:
            fh.write(data)
        t = sqlite3.connect(tmp)
        try:
            return int(t.execute("SELECT COUNT(*) FROM transactions").fetchone()[0])
        except sqlite3.Error as e:
            raise ValueError("Bukan file backup database yang valid") from e
        finally:
            t.close()
    finally:
        os.remove(tmp)


def restore_bytes(data: bytes):
    """GANTI seluruh database dengan file backup. Return jumlah transaksi."""
    n = inspect_backup(data)
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with open(DB_PATH, "wb") as fh:
        fh.write(data)
    init_db()  # migrasi kolom bila backup dari versi lama
    return n
