"""CLI chính: ``python3 -m tai_tao_anh``."""
from __future__ import annotations

import argparse
import os
import time

from .a4_notices import render_a4_du_hoc, render_a4_tong_hop, render_a4_xkld
from .assets import extract_assets
from .fonts import ensure_fonts
from .led_slides import render_slide1, render_slide2, render_slide3
from .standee import render_standee

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def build_targets(led_scale: float = 2.0):
    return {
        "01_LED_slide1_tong_quan_1920x1080.png": lambda p: render_slide1(p, scale=led_scale),
        "02_LED_slide2_du_hoc_1920x1080.png": lambda p: render_slide2(p, scale=led_scale),
        "03_LED_slide3_xkld_1920x1080.png": lambda p: render_slide3(p, scale=led_scale),
        "04_STANDEE_60x160cm_150dpi.png": lambda p: render_standee(p, scale=2.0),
        "05_THONG_BAO_A4_du_hoc.png": lambda p: render_a4_du_hoc(p, year2026=False, scale=2.0),
        "05_THONG_BAO_A4_du_hoc_2026.png": lambda p: render_a4_du_hoc(p, year2026=True, scale=2.0),
        "06_THONG_BAO_A4_xkld.png": lambda p: render_a4_xkld(p, year2026=False, scale=2.0),
        "06_THONG_BAO_A4_xkld_2026.png": lambda p: render_a4_xkld(p, year2026=True, scale=2.0),
        "09_THONG_BAO_A4_tong_hop.png": lambda p: render_a4_tong_hop(p, scale=2.0),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tái tạo toàn bộ 8 ảnh truyền thông PEX Việt Nam.")
    parser.add_argument("--src", default=BASE_DIR, help="Thư mục chứa ảnh/docx gốc để trích xuất tài nguyên")
    parser.add_argument("--out", default=os.path.join(BASE_DIR, "output"), help="Thư mục xuất ảnh (mặc định: ./output)")
    parser.add_argument("--only", nargs="*", help="Chỉ xuất các file có tên khớp chuỗi con (vd: slide1 a4_du_hoc standee)")
    parser.add_argument("--force-assets", action="store_true", help="Cắt lại tài nguyên ảnh chụp từ thư mục --src")
    parser.add_argument("--led-1080p", action="store_true", help="Xuất 3 slide LED ở 1920×1080 thay vì 3840×2160")
    args = parser.parse_args(argv)

    os.makedirs(args.out, exist_ok=True)
    print("1/3 Kiểm tra font...")
    ensure_fonts()
    print("2/3 Kiểm tra tài nguyên ảnh chụp (globe, people, logo, banners)...")
    extract_assets(args.src, force=args.force_assets)

    targets = build_targets(led_scale=1.0 if args.led_1080p else 2.0)
    if args.only:
        keys = [k for k in targets if any(sub.lower() in k.lower() for sub in args.only)]
    else:
        keys = list(targets.keys())

    print(f"3/3 Kết xuất {len(keys)} ảnh vào {args.out}...")
    for name in keys:
        t0 = time.time()
        out_path = os.path.join(args.out, name)
        targets[name](out_path)
        print(f"  ✓ {name} ({time.time() - t0:.2f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
