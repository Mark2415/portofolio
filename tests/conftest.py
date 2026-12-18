import os, sys, tempfile
# Harus sebelum modul db di-import: tes tidak boleh menyentuh data/finance.db asli.
os.environ["FINANCE_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
