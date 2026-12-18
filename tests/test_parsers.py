import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from datetime import date
import parsers as p

BCA = """REKENING TAHAPAN
PERIODE : NOVEMBER 2026
NO. REKENING : 1234567890
TANGGAL KETERANGAN CBG MUTASI SALDO
SALDO AWAL 5,000,000.00
01/11 TRSF E-BANKING DB 0111/FTSCY/WS95031 0000 150,000.00 DB
WARUNG MAKAN BU SRI
02/11 KARTU DEBIT 0211/INDOMARET 0000 45,500.00 DB 4,804,500.00
05/11 TRSF E-BANKING CR 0511/FTSCY/WS95051 0000 8,000,000.00 CR
GAJI PT MAJU
30/11 BUNGA 12,345.00 CR
30/11 PAJAK BUNGA 2,469.00 DB 12,837,376.00
Bersambung ke halaman berikut
SALDO AKHIR 12,837,376.00
MUTASI CR 8,012,345.00
MUTASI DB 197,969.00
"""
def test_amount():
    assert p.parse_amount("Rp 1.234.567") == 1234567
    assert p.parse_amount("1,234,567.00") == 1234567
    assert p.parse_amount("12.500,50") == 12501 or p.parse_amount("12.500,50") == 12500
    assert p.parse_amount("25000") == 25000
    assert p.parse_amount("Rp25.000") == 25000
    assert p.parse_amount("abc") is None

def test_bca():
    r = p.parse_bca_text(BCA)
    assert len(r) == 5, r
    assert r[0]["date"] == date(2026,11,1) and r[0]["type"]=="keluar" and r[0]["amount"]==150000
    assert "WARUNG MAKAN BU SRI" in r[0]["description"]
    assert r[1]["amount"]==45500 and r[1]["category"]=="Makanan & Minuman"
    assert r[2]["type"]=="masuk" and r[2]["amount"]==8000000 and r[2]["category"]=="Gaji"
    assert r[3]["type"]=="masuk" and r[4]["type"]=="keluar"

SP = """Riwayat Transaksi ShopeePay
29 Nov 2026 14:30
Pembayaran Indomaret
-Rp25.000
28 Nov 2026 09:10
Top Up dari BCA
+Rp100.000
27-11-2026
Cashback Shopee
Rp 2.500
"""
def test_shopee():
    r = p.parse_shopeepay_text(SP)
    assert len(r)==3, r
    assert r[0]["type"]=="keluar" and r[0]["amount"]==25000 and "Indomaret" in r[0]["description"]
    assert r[1]["type"]=="masuk" and r[1]["amount"]==100000 and r[1]["category"]=="Top Up"
    assert r[2]["type"]=="masuk" and r[2]["date"]==date(2026,11,27)

def test_receipt():
    lines = ["INDOMARET","JL. MERDEKA NO 1","29/11/2026 14:22","AQUA 600ML 2x 4.000 8.000","ROTI TAWAR 16.500",
             "SUBTOTAL 24.500","PPN 2.695","TOTAL 27.195","TUNAI 50.000","KEMBALI 22.805"]
    r = p.parse_receipt(lines)
    assert r["amount"]==27195, r
    assert r["date"]==date(2026,11,29) and r["merchant"]=="Indomaret"
    assert r["category"]=="Makanan & Minuman"

def test_csv():
    import io
    csv = b"Tanggal,Keterangan,Debit,Kredit\n01/11/2026,Beli kopi,25000,\n02/11/2026,Gaji,,5000000\n"
    r = p.df_to_rows(p.read_table(csv,"x.csv"),"bca")
    assert [x["type"] for x in r]==["keluar","masuk"] and r[1]["amount"]==5000000


def test_find_date_time_glued_by_ocr():
    assert p.find_date("12/11/202610:21") == date(2026, 11, 12)
    assert p.find_date("2026-11-1210:21") == date(2026, 11, 12)
    assert p.find_date("12/11/2026 10:21") == date(2026, 11, 12)
