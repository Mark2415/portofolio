"""Bangun file ekspor (CSV / XLSX) dari DataFrame transaksi."""
import io

import pandas as pd

EXPORT_COLS = {"date": "Tanggal", "type": "Jenis", "amount": "Nominal", "category": "Kategori",
               "description": "Keterangan", "account": "Sumber", "pocket": "Kantong",
               "tag": "Tag", "lunas": "Lunas", "source": "Asal data"}


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    out = df.sort_values(["date", "id"]).copy()
    out["lunas"] = out["lunas"].map({True: "ya", False: ""})
    out["account"] = out["account"].replace("", "Lupa")
    return out[list(EXPORT_COLS)].rename(columns=EXPORT_COLS)


def to_csv(df: pd.DataFrame) -> bytes:
    return prepare(df).to_csv(index=False).encode("utf-8-sig")  # BOM: terbuka rapi di Excel


def to_xlsx(df: pd.DataFrame) -> bytes:
    data = prepare(df)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        data.to_excel(xw, sheet_name="Transaksi", index=False)
        piv = (data.pivot_table(index="Kategori", columns="Jenis", values="Nominal", aggfunc="sum", fill_value=0)
               .reset_index())
        for c in ("masuk", "keluar"):
            if c not in piv:
                piv[c] = 0
        piv = piv[["Kategori", "masuk", "keluar"]].rename(columns={"masuk": "Pemasukan", "keluar": "Pengeluaran"})
        piv.to_excel(xw, sheet_name="Ringkasan", index=False)
        for name, frame in (("Transaksi", data), ("Ringkasan", piv)):
            ws = xw.sheets[name]
            for i, col in enumerate(frame.columns, 1):
                width = min(max(len(str(col)), *(len(str(v)) for v in frame[col].head(200))) + 2, 50)
                ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = width
            ws.freeze_panes = "A2"
        for sheet, colname, frame in (("Transaksi", "Nominal", data), ("Ringkasan", "Pemasukan", piv),
                                      ("Ringkasan", "Pengeluaran", piv)):
            ws = xw.sheets[sheet]
            idx = list(frame.columns).index(colname) + 1
            for row in ws.iter_rows(min_row=2, min_col=idx, max_col=idx):
                for cell in row:
                    cell.number_format = "#,##0"
    return buf.getvalue()
