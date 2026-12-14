"""Quản lý font: tự tải Google Fonts (OFL) về thư mục ``fonts/`` và cache ImageFont.

Font dùng trong thiết kế gốc (đã đối chiếu trực quan):
  * Be Vietnam Pro  – toàn bộ chữ thân bài, nhãn, bảng.
  * Anton           – tiêu đề lớn, giá tiền, số điện thoại.
  * Dancing Script  – khẩu hiệu "Kết nối lao động — Kiến tạo tương lai".
"""
from __future__ import annotations

import os
import sys
import urllib.request
from functools import lru_cache

from PIL import ImageFont

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
_GF = "https://github.com/google/fonts/raw/main/ofl"

# tên logic -> (tên file cục bộ, url, variation weight hoặc None)
FONT_SOURCES: dict[str, tuple[str, str, int | None]] = {
    "regular": ("BeVietnamPro-Regular.ttf", f"{_GF}/bevietnampro/BeVietnamPro-Regular.ttf", None),
    "medium": ("BeVietnamPro-Medium.ttf", f"{_GF}/bevietnampro/BeVietnamPro-Medium.ttf", None),
    "semibold": ("BeVietnamPro-SemiBold.ttf", f"{_GF}/bevietnampro/BeVietnamPro-SemiBold.ttf", None),
    "bold": ("BeVietnamPro-Bold.ttf", f"{_GF}/bevietnampro/BeVietnamPro-Bold.ttf", None),
    "extrabold": ("BeVietnamPro-ExtraBold.ttf", f"{_GF}/bevietnampro/BeVietnamPro-ExtraBold.ttf", None),
    "italic": ("BeVietnamPro-Italic.ttf", f"{_GF}/bevietnampro/BeVietnamPro-Italic.ttf", None),
    "mediumitalic": ("BeVietnamPro-MediumItalic.ttf", f"{_GF}/bevietnampro/BeVietnamPro-MediumItalic.ttf", None),
    "semibolditalic": ("BeVietnamPro-SemiBoldItalic.ttf", f"{_GF}/bevietnampro/BeVietnamPro-SemiBoldItalic.ttf", None),
    "bolditalic": ("BeVietnamPro-BoldItalic.ttf", f"{_GF}/bevietnampro/BeVietnamPro-BoldItalic.ttf", None),
    "anton": ("Anton-Regular.ttf", f"{_GF}/anton/Anton-Regular.ttf", None),
    "script": ("DancingScript-VF.ttf", f"{_GF}/dancingscript/DancingScript%5Bwght%5D.ttf", 700),
}

# Font hệ thống dự phòng khi không tải được (không có mạng).
_FALLBACK = {
    "anton": ["/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"],
    "script": ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"],
    "italic": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"],
    "bold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "regular": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
}


def ensure_fonts(verbose: bool = True) -> None:
    """Tải các font còn thiếu (chỉ chạy lần đầu)."""
    os.makedirs(FONT_DIR, exist_ok=True)
    for key, (fname, url, _) in FONT_SOURCES.items():
        path = os.path.join(FONT_DIR, fname)
        if os.path.exists(path) and os.path.getsize(path) > 10_000:
            continue
        try:
            if verbose:
                print(f"  ↓ tải font {fname}")
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
                f.write(r.read())
        except Exception as exc:  # pragma: no cover - phụ thuộc mạng
            print(f"  ! không tải được {fname}: {exc} (sẽ dùng font dự phòng)", file=sys.stderr)


def _fallback_path(key: str) -> str:
    if "italic" in key:
        cands = _FALLBACK["italic"]
    elif key in ("anton", "script"):
        cands = _FALLBACK[key]
    elif key in ("regular", "medium"):
        cands = _FALLBACK["regular"]
    else:
        cands = _FALLBACK["bold"]
    for c in cands:
        if os.path.exists(c):
            return c
    raise FileNotFoundError(f"Không tìm thấy font cho '{key}'")


@lru_cache(maxsize=512)
def get_font(key: str, size_px: int) -> ImageFont.FreeTypeFont:
    fname, _, weight = FONT_SOURCES[key]
    path = os.path.join(FONT_DIR, fname)
    if not os.path.exists(path):
        path, weight = _fallback_path(key), None
    font = ImageFont.truetype(path, max(1, int(size_px)), layout_engine=ImageFont.Layout.RAQM
                              if _has_raqm() else ImageFont.Layout.BASIC)
    if weight is not None:
        try:
            font.set_variation_by_axes([weight])
        except Exception:
            pass
    return font


@lru_cache(maxsize=1)
def _has_raqm() -> bool:
    from PIL import features

    return bool(features.check("raqm"))
