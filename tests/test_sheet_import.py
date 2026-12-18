import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from datetime import date
import sheet_import as si

def test_tags():
    assert si.extract_tags("kopi (um) v") == ("um", True)
    assert si.extract_tags("beli obat (um v)") == ("um", True)
    assert si.extract_tags("Uang hadiah (um,d)") == ("um,d", False)
    assert si.extract_tags("(d) buat tutup") == ("d", False)
    assert si.extract_tags("makan bareng (u budi v)") == ("u:budi", True)
    assert si.extract_tags("tarik tunai (b budi)") == ("b:budi", False)
    assert si.extract_tags("beli kopi") == ("", False)

def test_dates():
    assert si.resolve_date("05", 2026, 3, None)[0] == date(2026, 3, 5)
    assert si.resolve_date("0127", 2026, None, None)[0] == date(2026, 1, 27)
    assert si.resolve_date("301", 2026, None, None)[0] == date(2026, 3, 1)
    d, f = si.resolve_date("0207", 2026, None, date(2026, 6, 27))
    assert d == date(2026, 7, 2) and f
    assert si.resolve_date("0000", 2026, None, date(2026, 2, 9))[1]

def test_synthetic_sheet():
    txt = ("## Sheet name: Jan\nJanuari,,,,,,,,,,Total\nMasuk,,,,,Keluar\n"
           "Tanggal,Keterangan,Nominal,Sumber,,Tanggal,Keterangan,Nominal,Sumber,,Total,\"100.000,00\",Total,\"60.000,00\"\n"
           "05,gaji,\"100.000,00\",ATM,,03,kopi (um),\"25.000,00\",ATM\n"
           ",,,,,04,top up dana,\"35.000,00\",ATM\n").encode()
    rows, rep, flagged, pairs = si.import_workbook(txt, "x.txt", 2026)
    assert len(rows) == 3 and rep[0]["cocok"]
    um = [r for r in rows if r["tag"] == "um"][0]
    assert um["amount"] == 25000 and not um["lunas"]


def test_format_2025_synthetic():
    txt = ("## Sheet name: Oktober\nOktober\n,Uang masuk,,,Uang Keluar,,,Sisa Angaran\n"
           ",1000,Keterangan,,400,Keterangan,,600\n"
           ",1000,uang bulanan,,100,kopi (um) v\n"
           ",,,,200,tutup uang (\u2206)\n"
           ",,,,100,makan\n"
           "## Sheet name: uang (D)\nuang (\u2206)\n,Uang masuk,,,Uang Keluar,,,Sisa\n"
           ",500,Keterangan,,50,Keterangan,,450\n"
           ",500,oktober (08),,50,beli sabun\n"
           "## Sheet name: Themeplate\n(bulan)\n,Uang masuk,,,Uang Keluar\n").encode()
    rows, rep, flagged, pairs = si.import_workbook(txt, "k 25.txt", 2025)
    assert all(r["cocok"] for r in rep), rep
    okt = [r for r in rows if r["_tab"] == "Oktober"]
    assert len(okt) == 4 and all(r["date"] == date(2025, 10, 1) for r in okt)
    assert [r for r in okt if r["description"].startswith("tutup")][0]["category"] == "Transfer Internal"
    kopi = [r for r in okt if r["description"].startswith("kopi")][0]
    assert kopi["tag"] == "um" and kopi["lunas"]
    tab = [r for r in rows if r["pocket"] == "Tabungan"]
    assert any(r["date"] == date(2025, 10, 8) for r in tab)

def test_guess_year_and_category():
    assert si.guess_year("Keuangan pribadi 25.xlsx", 2026) == 2025
    assert si.guess_year("Keuangan Pribadi 26.xlsx", 2000) == 2026
    from parsers import guess_category
    assert guess_category("tabungan november", "masuk") == "Transfer Masuk"
    assert guess_category("bunga tabungan", "masuk") == "Bunga"
