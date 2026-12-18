"""OCR struk. RapidOCR (onnx, offline, tanpa instal Tesseract)."""
import io

import numpy as np
from PIL import Image, ImageOps

_engine = None


def _get_engine():
    global _engine
    if _engine is None:
        from rapidocr_onnxruntime import RapidOCR
        _engine = RapidOCR()
    return _engine


def ocr_lines(image_bytes: bytes, max_side=1800):
    """Return list baris teks (kata sebaris digabung kiri->kanan)."""
    img = Image.open(io.BytesIO(image_bytes))
    img = ImageOps.exif_transpose(img).convert("RGB")
    if max(img.size) > max_side:
        img.thumbnail((max_side, max_side))
    result, _ = _get_engine()(np.array(img))
    if not result:
        return []
    items = []
    for box, text, _score in result:
        ys = [p[1] for p in box]
        xs = [p[0] for p in box]
        items.append({"y": sum(ys) / 4, "h": max(ys) - min(ys), "x": min(xs), "t": text})
    items.sort(key=lambda i: i["y"])
    lines, cur = [], []
    for it in items:
        if cur and abs(it["y"] - cur[-1]["y"]) <= max(it["h"], cur[-1]["h"]) * 0.6:
            cur.append(it)
        else:
            if cur:
                lines.append(cur)
            cur = [it]
    if cur:
        lines.append(cur)
    return [" ".join(i["t"] for i in sorted(l, key=lambda i: i["x"])) for l in lines]
