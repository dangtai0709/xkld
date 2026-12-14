"""Bộ icon vector đơn giản (line-icon kiểu Lucide) vẽ bằng Pillow với supersampling.

Mỗi icon được mô tả trong hệ toạ độ chuẩn 24×24 (giống Lucide/Feather) rồi phóng
to tới kích thước yêu cầu, nên nét luôn sắc ở mọi độ phân giải.
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

from .canvas import Canvas, make_fill

SS = 4  # hệ số supersampling


class _Pen:
    def __init__(self, px: int, stroke: float):
        self.n = px * SS
        self.k = self.n / 24.0
        self.m = Image.new("L", (self.n, self.n), 0)
        self.d = ImageDraw.Draw(self.m)
        self.w = max(1, int(round(stroke * self.k)))

    def P(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def line(self, *pts, w=None):
        w = self.w if w is None else max(1, int(w * self.k))
        P = self.P(pts)
        self.d.line(P, fill=255, width=w, joint="curve")
        for q in (P[0], P[-1]):
            self.d.ellipse((q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2), fill=255)

    def poly(self, *pts, fill=True):
        if fill:
            self.d.polygon(self.P(pts), fill=255)
        else:
            self.line(*(list(pts) + [pts[0]]))

    def rect(self, x0, y0, x1, y1, r=0, fill=False):
        b = (x0 * self.k, y0 * self.k, x1 * self.k, y1 * self.k)
        if fill:
            self.d.rounded_rectangle(b, radius=r * self.k, fill=255)
        else:
            self.d.rounded_rectangle(b, radius=r * self.k, outline=255, width=self.w)

    def circle(self, cx, cy, r, fill=False, erase=False):
        b = ((cx - r) * self.k, (cy - r) * self.k, (cx + r) * self.k, (cy + r) * self.k)
        if fill or erase:
            self.d.ellipse(b, fill=0 if erase else 255)
        else:
            self.d.ellipse(b, outline=255, width=self.w)

    def arc(self, cx, cy, r, a0, a1, w=None):
        w = self.w if w is None else max(1, int(w * self.k))
        b = ((cx - r) * self.k, (cy - r) * self.k, (cx + r) * self.k, (cy + r) * self.k)
        self.d.arc(b, a0, a1, fill=255, width=w)

    def erase_rect(self, x0, y0, x1, y1):
        self.d.rectangle((x0 * self.k, y0 * self.k, x1 * self.k, y1 * self.k), fill=0)

    def mask(self, px):
        return self.m.resize((px, px), Image.LANCZOS)


# ------------------------------------------------------------------ định nghĩa
def _check(p: _Pen):
    p.line((6.5, 12.5), (10.5, 16.2), (17.5, 8.5))


def _check_circle(p: _Pen):
    p.circle(12, 12, 10)
    p.line((7.5, 12.3), (10.8, 15.4), (16.6, 9.2))


def _cap(p: _Pen):  # mũ tốt nghiệp
    p.poly((12, 4.5), (23, 9.5), (12, 14.5), (1, 9.5), fill=False)
    p.line((5.5, 11.6), (5.5, 16.5))
    p.arc(12, 13.5, 6.5, 20, 160)
    p.line((5.5, 16.5), (5.8, 16.9))
    p.line((21.5, 10), (21.5, 15))


def _book(p: _Pen):  # sách mở
    p.line((2, 5), (8, 5))
    p.arc(8, 9, 4, 270, 360)
    p.line((12, 9), (12, 21))
    p.line((2, 5), (2, 18), (9, 18))
    p.arc(9, 21, 3, 270, 360)
    p.line((22, 5), (16, 5))
    p.arc(16, 9, 4, 180, 270)
    p.line((22, 5), (22, 18), (15, 18))
    p.arc(15, 21, 3, 180, 270)


def _briefcase(p: _Pen):
    p.rect(2.5, 7, 21.5, 20, r=2.5)
    p.rect(8, 3.5, 16, 7.5, r=1.5)
    p.line((8, 7), (8, 20))
    p.line((16, 7), (16, 20))


def _helmet(p: _Pen):  # mũ bảo hộ
    p.arc(12, 15, 8.5, 180, 360)
    p.line((2, 17), (22, 17))
    p.rect(2, 15.5, 22, 18.5, r=1.2)
    p.line((10, 6.8), (10, 11))
    p.line((14, 6.8), (14, 11))


def _wallet(p: _Pen):
    p.rect(3, 6, 21, 19.5, r=2.5)
    p.line((3, 9.5), (17, 9.5))
    p.line((5, 6), (16, 3.5), (17.5, 6))
    p.rect(14.5, 11.5, 21, 16, r=1.5)
    p.circle(17, 13.75, 0.9, fill=True)


def _piggy(p: _Pen):
    p.d.ellipse((3.5 * p.k, 6.5 * p.k, 19.5 * p.k, 19 * p.k), outline=255, width=p.w)
    p.line((7, 18), (7, 21))
    p.line((15.5, 18), (15.5, 21))
    p.line((19.2, 11), (21.5, 10.5), (21.5, 14), (19.4, 14))
    p.line((7.5, 7.5), (6, 4), (10, 6.6))
    p.circle(15, 11, 0.9, fill=True)
    p.line((10, 9.2), (13, 9.2))


def _money(p: _Pen):  # tờ tiền
    p.rect(2, 6, 22, 18, r=2)
    p.circle(12, 12, 2.8)
    p.line((5.5, 9.5), (5.6, 9.5))
    p.line((18.4, 14.5), (18.5, 14.5))


def _users(p: _Pen):
    p.circle(9.2, 7.5, 3.3)
    p.arc(9.2, 20.5, 6.2, 205, 335)
    p.arc(15.3, 7.7, 3.1, 290, 80)
    p.arc(15.5, 20.5, 6.0, 265, 335)


def _doc(p: _Pen):
    p.poly((5, 2.5), (14.5, 2.5), (19, 7), (19, 21.5), (5, 21.5), fill=False)
    p.line((14.5, 2.5), (14.5, 7), (19, 7))
    p.line((8.5, 12), (15.5, 12))
    p.line((8.5, 15.5), (15.5, 15.5))
    p.line((8.5, 8.5), (11, 8.5))


def _plane_dep(p: _Pen):  # máy bay cất cánh
    p.line((2.5, 21), (21.5, 21))
    p.poly((3, 14.5), (5, 13.6), (7.5, 15), (12, 12.8), (7, 6.5), (9.3, 5.8), (15.8, 10.8), (19.5, 9),
           (21.5, 9.6), (20.5, 11.4), (6.5, 18), fill=True)


def _plane(p: _Pen):  # máy bay hướng sang phải (giống icon lộ trình)
    p.poly((21.5, 12), (17.5, 10.2), (13.5, 10.2), (8.8, 3.2), (6.8, 3.2), (9.5, 10.2),
           (5.2, 10.2), (3.5, 7.5), (2.2, 7.5), (3.5, 12), (2.2, 16.5), (3.5, 16.5),
           (5.2, 13.8), (9.5, 13.8), (6.8, 20.8), (8.8, 20.8), (13.5, 13.8), (17.5, 13.8), fill=True)


def _calendar(p: _Pen):
    p.rect(3, 4.5, 21, 21, r=2.5)
    p.line((3, 9.5), (21, 9.5))
    p.line((8, 2.5), (8, 6.5))
    p.line((16, 2.5), (16, 6.5))
    p.line((8.5, 15.2), (11, 17.5), (15.8, 12.8))


def _devices(p: _Pen):  # màn hình + điện thoại
    p.rect(2, 4.5, 15.5, 15, r=1.8)
    p.line((6.5, 18.5), (11, 18.5))
    p.line((8.8, 15), (8.8, 18.5))
    p.erase_rect(14.5, 9, 22.5, 21)
    p.rect(15.2, 9.5, 21.8, 20.5, r=1.8)


def _award(p: _Pen):
    p.circle(12, 8.5, 5.8)
    p.line((8.6, 13.3), (7, 21.5), (12, 18.8), (17, 21.5), (15.4, 13.3))


def _sparkle(p: _Pen):  # ngôi sao lấp lánh 4 cánh (đặc)
    def star(cx, cy, r, k=0.28):
        pts = []
        for i in range(8):
            a = math.pi / 4 * i - math.pi / 2
            rr = r if i % 2 == 0 else r * k
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        p.poly(*pts, fill=True)
    star(10, 13, 9.2)
    star(19.5, 5, 4.3)
    star(19.5, 19, 2.6)


def _pin(p: _Pen):  # định vị
    p.arc(12, 10, 7.5, 150, 390)
    p.line((5.6, 13.6), (12, 21.8), (18.4, 13.6))
    p.circle(12, 10, 2.8)


def _phone(p: _Pen):  # điện thoại + sóng
    p.poly((5, 2.5), (8.8, 2.5), (10.5, 7.2), (8.2, 9), (9.5, 11.8), (12.2, 14.5), (15, 15.8), (16.8, 13.5),
           (21.5, 15.2), (21.5, 19), (19.5, 21.4), (14, 20.5), (9, 17.5), (5.5, 13.5), (3, 8.5), (3, 5), fill=False)
    p.arc(14, 10, 5, 270, 360)
    p.arc(14, 10, 9, 270, 360)


def _shield(p: _Pen):
    p.poly((12, 2.5), (20, 5.5), (20, 11.5), (17.8, 17), (12, 21.5), (6.2, 17), (4, 11.5), (4, 5.5), fill=False)
    p.line((8.6, 12), (11, 14.4), (15.6, 9.6))


def _school(p: _Pen):  # tòa nhà đào tạo
    p.poly((12, 2.5), (21, 7.5), (3, 7.5), fill=False)
    p.line((3, 21), (21, 21))
    p.line((5, 10), (5, 18.5))
    p.line((9.7, 10), (9.7, 18.5))
    p.line((14.3, 10), (14.3, 18.5))
    p.line((19, 10), (19, 18.5))


def _hand_coins(p: _Pen):  # bàn tay đỡ đồng xu
    p.circle(15.5, 6.5, 3.6)
    p.line((2.5, 13.5), (5.5, 13.5), (9, 12), (13, 12.5), (13.5, 14.5), (10, 15))
    p.line((13.5, 14.5), (18.5, 12.6), (20.5, 13.6), (14, 18.8), (8.5, 19.2), (5.5, 18))
    p.line((2.5, 18), (5.5, 18))


def _handshake(p: _Pen):
    p.line((2.5, 9), (6.5, 7), (12, 10.5), (17.5, 7), (21.5, 9))
    p.line((2.5, 14), (8.5, 19.2), (10.5, 17.6))
    p.line((21.5, 14), (15.5, 19.2), (13.5, 17.6))
    p.line((9.5, 12), (14.5, 16.5))
    p.line((12, 10.5), (16, 14.5))


def _table(p: _Pen):
    p.rect(3, 4, 21, 20, r=2)
    p.line((3, 9.5), (21, 9.5))
    p.line((9, 9.5), (9, 20))
    p.line((3, 14.8), (21, 14.8))


def _ribbon(p: _Pen):  # huy chương (icon bảng so sánh)
    p.circle(12, 9, 6)
    p.line((8.6, 14), (7.5, 21.5), (12, 19.3), (16.5, 21.5), (15.4, 14))


ICONS = {
    "check": _check, "check_circle": _check_circle, "cap": _cap, "book": _book, "briefcase": _briefcase,
    "helmet": _helmet, "wallet": _wallet, "piggy": _piggy, "money": _money, "users": _users, "doc": _doc,
    "plane_dep": _plane_dep, "plane": _plane, "calendar": _calendar, "devices": _devices, "award": _award,
    "sparkle": _sparkle, "pin": _pin, "phone": _phone, "shield": _shield, "school": _school,
    "hand_coins": _hand_coins, "handshake": _handshake, "table": _table, "ribbon": _ribbon,
}


def icon_mask(name: str, px: int, stroke: float = 2.0) -> Image.Image:
    pen = _Pen(px, stroke)
    ICONS[name](pen)
    return pen.mask(px)


def icon(c: Canvas, name: str, cx: float, cy: float, size: float, color="#ffffff", stroke: float = 2.0,
         opacity: float = 1.0):
    """Vẽ icon tâm (cx, cy), cạnh `size` (đơn vị thiết kế). color có thể là gradient."""
    px = max(4, c.p(size))
    m = icon_mask(name, px, stroke)
    c.paste_masked(make_fill((px, px), color), m, (c.p(cx) - px // 2, c.p(cy) - px // 2), opacity)
