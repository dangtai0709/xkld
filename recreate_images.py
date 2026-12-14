#!/usr/bin/env python3
"""Script chạy nhanh để tái tạo toàn bộ 8 ảnh trong thư mục hiện tại.

Cách dùng:
    python3 recreate_images.py                   # xuất toàn bộ 8 ảnh vào ./output
    python3 recreate_images.py --only slide1     # chỉ xuất ảnh khớp 'slide1'
    python3 recreate_images.py --led-1080p       # xuất 3 LED slide ở 1920x1080
    python3 recreate_images.py --out ./ket_qua   # đổi thư mục đích
"""
from tai_tao_anh.__main__ import main

if __name__ == "__main__":
    raise SystemExit(main())
