"""Canvas: lớp vẽ cấp thấp làm việc theo *đơn vị thiết kế* (design units).

Mọi toạ độ/kích thước truyền vào đều là đơn vị thiết kế; Canvas nhân với ``scale``
để ra pixel thật. Nhờ vậy cùng một layout có thể xuất ở nhiều độ phân giải.
"""
from __future__ import annotations

import math
import re
import unicodedata
from typing import Iterable, Sequence

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from .fonts import get_font

Color = tuple  # (r, g, b) hoặc (r, g, b, a)


# --------------------------------------------------------------------------- màu
def rgb(c) -> tuple:
    """'#rrggbb' | (r,g,b) | (r,g,b,a) -> (r,g,b,a)."""
    if isinstance(c, str):
        c = c.lstrip("#")
        if len(c) == 6:
            return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), 255)
        if len(c) == 8:
            return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), int(c[6:8], 16))
        raise ValueError(c)
    if len(c) == 3:
        return (c[0], c[1], c[2], 255)
    return tuple(c)


def with_alpha(c, a: float) -> tuple:
    r, g, b, aa = rgb(c)
    return (r, g, b, int(round(aa * a)))


def mix(c1, c2, t: float) -> tuple:
    a, b = rgb(c1), rgb(c2)
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(4))


def _interp(stops: Sequence[tuple[float, tuple]], t: float) -> tuple:
    if t <= stops[0][0]:
        return stops[0][1]
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1:
            return mix(c0, c1, 0 if p1 == p0 else (t - p0) / (p1 - p0))
    return stops[-1][1]


def norm_stops(stops) -> list[tuple[float, tuple]]:
    """Chấp nhận [c1, c2, ...] hoặc [(pos, c), ...]."""
    out = []
    n = len(stops)
    for i, s in enumerate(stops):
        if isinstance(s, tuple) and len(s) == 2 and isinstance(s[0], (int, float)) and not isinstance(s[1], (int, float)):
            out.append((float(s[0]), rgb(s[1])))
        else:
            out.append((i / max(1, n - 1), rgb(s)))
    return out


# ------------------------------------------------------------------ gradient img
def linear_gradient(size: tuple[int, int], stops, angle: float = 90.0) -> Image.Image:
    """Ảnh RGBA gradient tuyến tính.

    angle (độ, kiểu CSS): 90 = trái→phải, 180 = trên→dưới, 135 = chéo xuống phải.
    """
    w, h = max(1, int(size[0])), max(1, int(size[1]))
    st = norm_stops(stops)
    rad = math.radians(angle)
    dx, dy = math.sin(rad), -math.cos(rad)
    # độ dài gradient theo CSS
    L = abs(w * dx) + abs(h * dy)
    n = 512
    strip = Image.new("RGBA", (n, 1))
    strip.putdata([_interp(st, i / (n - 1)) for i in range(n)])
    if abs(dy) < 1e-6:  # ngang
        g = strip.resize((w, 1), Image.BILINEAR).resize((w, h), Image.NEAREST)
        return g if dx > 0 else g.transpose(Image.FLIP_LEFT_RIGHT)
    if abs(dx) < 1e-6:  # dọc
        g = strip.resize((h, 1), Image.BILINEAR).transpose(Image.ROTATE_270).resize((w, h), Image.NEAREST)
        return g if dy > 0 else g.transpose(Image.FLIP_TOP_BOTTOM)
    # tổng quát: tính trực tiếp trên lưới thô rồi phóng to (mượt, nhanh)
    gw, gh = min(w, 256), min(h, 256)
    small = Image.new("RGBA", (gw, gh))
    px = []
    for j in range(gh):
        y = (j + 0.5) / gh * h - h / 2
        for i in range(gw):
            x = (i + 0.5) / gw * w - w / 2
            t = (x * dx + y * dy) / L + 0.5
            px.append(_interp(st, min(1, max(0, t))))
    small.putdata(px)
    return small.resize((w, h), Image.BICUBIC)


def radial_gradient(size: tuple[int, int], stops) -> Image.Image:
    w, h = max(1, int(size[0])), max(1, int(size[1]))
    st = norm_stops(stops)
    gw, gh = min(w, 200), min(h, 200)
    small = Image.new("RGBA", (gw, gh))
    px = []
    for j in range(gh):
        y = (j + 0.5) / gh * 2 - 1
        for i in range(gw):
            x = (i + 0.5) / gw * 2 - 1
            px.append(_interp(st, min(1.0, math.hypot(x, y))))
    small.putdata(px)
    return small.resize((w, h), Image.BICUBIC)


def make_fill(size, fill) -> Image.Image:
    """fill: màu | ('lin', angle, stops) | ('rad', stops) | Image."""
    w, h = size
    if isinstance(fill, Image.Image):
        return fill.resize((w, h), Image.LANCZOS) if fill.size != (w, h) else fill
    if isinstance(fill, tuple) and fill and fill[0] == "lin":
        return linear_gradient((w, h), fill[2], fill[1])
    if isinstance(fill, tuple) and fill and fill[0] == "rad":
        return radial_gradient((w, h), fill[1])
    return Image.new("RGBA", (w, h), rgb(fill))


# ------------------------------------------------------------------- rich text
_TOKEN = re.compile(r"(\*\*.+?\*\*|\[r\].+?\[/r\]|\[b\].+?\[/b\]|\[g\].+?\[/g\])")


def parse_rich(text: str) -> list[tuple[str, str]]:
    """Cú pháp: **đậm**, [r]đỏ đậm[/r], [b]xanh đậm[/b], [g]xám thường[/g]."""
    out = []
    for part in _TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**"):
            out.append(("bold", part[2:-2]))
        elif part.startswith("[r]"):
            out.append(("red", part[3:-4]))
        elif part.startswith("[b]"):
            out.append(("blue", part[3:-4]))
        elif part.startswith("[g]"):
            out.append(("grey", part[3:-4]))
        else:
            out.append(("normal", part))
    return out


# ---------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w: float, h: float, scale: float, bg="#ffffff"):
        self.W, self.H, self.s = w, h, scale
        self.img = Image.new("RGBA", (self.p(w), self.p(h)), rgb(bg))

    # ---- đơn vị
    def p(self, v: float) -> int:
        return int(round(v * self.s))

    def pbox(self, x, y, w, h) -> tuple[int, int, int, int]:
        return (self.p(x), self.p(y), self.p(x + w), self.p(y + h))

    def font(self, key: str, size: float):
        return get_font(key, int(round(size * self.s)))

    # ---- compositing
    def composite(self, layer: Image.Image, xy_px=(0, 0), opacity: float = 1.0):
        if opacity < 1:
            a = layer.getchannel("A").point(lambda v: int(v * opacity))
            layer = layer.copy()
            layer.putalpha(a)
        x, y = int(xy_px[0]), int(xy_px[1])
        # cắt phần nằm ngoài canvas
        W, H = self.img.size
        if x >= W or y >= H or x + layer.width <= 0 or y + layer.height <= 0:
            return
        cx0, cy0 = max(0, -x), max(0, -y)
        cx1, cy1 = min(layer.width, W - x), min(layer.height, H - y)
        if cx0 or cy0 or cx1 < layer.width or cy1 < layer.height:
            layer = layer.crop((cx0, cy0, cx1, cy1))
            x, y = x + cx0, y + cy0
        self.img.alpha_composite(layer, (x, y))

    def paste_masked(self, fill_img: Image.Image, mask: Image.Image, xy_px=(0, 0), opacity=1.0):
        layer = fill_img.copy()
        a = ImageChops.multiply(layer.getchannel("A"), mask)
        layer.putalpha(a)
        self.composite(layer, xy_px, opacity)

    # ---- hình học
    def _rr_mask(self, wp, hp, rp, ss=2) -> Image.Image:
        m = Image.new("L", (wp * ss, hp * ss), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, wp * ss - 1, hp * ss - 1), radius=rp * ss, fill=255)
        return m.resize((wp, hp), Image.LANCZOS) if ss > 1 else m

    def shadow(self, x, y, w, h, r=0, color="#0b3a7a", opacity=0.18, blur=12, dx=0, dy=6, spread=0):
        pad = self.p(blur * 3 + abs(spread))
        wp, hp, rp = self.p(w + 2 * spread), self.p(h + 2 * spread), self.p(r + spread)
        m = Image.new("L", (wp + 2 * pad, hp + 2 * pad), 0)
        ImageDraw.Draw(m).rounded_rectangle((pad, pad, pad + wp, pad + hp), radius=rp, fill=255)
        m = m.filter(ImageFilter.GaussianBlur(self.p(blur)))
        layer = Image.new("RGBA", m.size, rgb(color))
        layer.putalpha(m.point(lambda v: int(v * opacity)))
        self.composite(layer, (self.p(x - spread + dx) - pad, self.p(y - spread + dy) - pad))

    def rrect(self, x, y, w, h, r=0, fill=None, outline=None, width=0.0, opacity=1.0, shadow=None):
        """Hình chữ nhật bo góc; fill có thể là màu/gradient; shadow=dict tham số shadow()."""
        if shadow:
            self.shadow(x, y, w, h, r, **shadow)
        wp, hp, rp = self.p(w), self.p(h), self.p(r)
        if wp <= 0 or hp <= 0:
            return
        mask = self._rr_mask(wp, hp, rp)
        if fill is not None:
            self.paste_masked(make_fill((wp, hp), fill), mask, (self.p(x), self.p(y)), opacity)
        if outline is not None and width > 0:
            bw = max(1, self.p(width))
            inner = Image.new("L", (wp, hp), 0)
            if wp > 2 * bw and hp > 2 * bw:
                inner.paste(self._rr_mask(wp - 2 * bw, hp - 2 * bw, max(0, rp - bw)), (bw, bw))
            ring = ImageChops.subtract(mask, inner)
            self.paste_masked(make_fill((wp, hp), outline), ring, (self.p(x), self.p(y)), opacity)

    def ellipse(self, x, y, w, h, fill=None, outline=None, width=0.0, opacity=1.0, ss=3):
        wp, hp = self.p(w), self.p(h)
        m = Image.new("L", (wp * ss, hp * ss), 0)
        ImageDraw.Draw(m).ellipse((0, 0, wp * ss - 1, hp * ss - 1), fill=255)
        mask = m.resize((wp, hp), Image.LANCZOS)
        if fill is not None:
            self.paste_masked(make_fill((wp, hp), fill), mask, (self.p(x), self.p(y)), opacity)
        if outline is not None and width > 0:
            bw = self.p(width) * ss
            m2 = Image.new("L", (wp * ss, hp * ss), 0)
            ImageDraw.Draw(m2).ellipse((0, 0, wp * ss - 1, hp * ss - 1), outline=255, width=bw)
            ring = m2.resize((wp, hp), Image.LANCZOS)
            self.paste_masked(make_fill((wp, hp), outline), ring, (self.p(x), self.p(y)), opacity)

    def circle(self, cx, cy, r, **kw):
        self.ellipse(cx - r, cy - r, 2 * r, 2 * r, **kw)

    def polygon(self, pts: Iterable[tuple[float, float]], fill, opacity=1.0, blur=0.0, ss=2):
        pts = list(pts)
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        x0, y0 = self.p(min(xs)), self.p(min(ys))
        pad = self.p(blur * 3) if blur else 0
        wp, hp = self.p(max(xs)) - x0 + 1 + 2 * pad, self.p(max(ys)) - y0 + 1 + 2 * pad
        m = Image.new("L", (wp * ss, hp * ss), 0)
        ImageDraw.Draw(m).polygon([((self.p(a) - x0 + pad) * ss, (self.p(b) - y0 + pad) * ss) for a, b in pts], fill=255)
        mask = m.resize((wp, hp), Image.LANCZOS)
        if blur:
            mask = mask.filter(ImageFilter.GaussianBlur(self.p(blur)))
        self.paste_masked(make_fill((wp, hp), fill), mask, (x0 - pad, y0 - pad), opacity)

    def line(self, x0, y0, x1, y1, color, width=1.0, opacity=1.0):
        self.polyline([(x0, y0), (x1, y1)], color, width, opacity)

    def polyline(self, pts, color, width=1.0, opacity=1.0, ss=3):
        pts = list(pts)
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        pad = self.p(width) + 2
        x0, y0 = self.p(min(xs)) - pad, self.p(min(ys)) - pad
        wp, hp = self.p(max(xs)) - x0 + pad + 1, self.p(max(ys)) - y0 + pad + 1
        m = Image.new("L", (wp * ss, hp * ss), 0)
        d = ImageDraw.Draw(m)
        P = [((self.p(a) - x0) * ss, (self.p(b) - y0) * ss) for a, b in pts]
        lw = max(1, int(round(width * self.s * ss)))
        d.line(P, fill=255, width=lw, joint="curve")
        for q in (P[0], P[-1]):  # đầu tròn
            d.ellipse((q[0] - lw / 2, q[1] - lw / 2, q[0] + lw / 2, q[1] + lw / 2), fill=255)
        self.paste_masked(make_fill((wp, hp), color), m.resize((wp, hp), Image.LANCZOS), (x0, y0), opacity)

    def image(self, im: Image.Image, x, y, w=None, h=None, opacity=1.0, mask: Image.Image | None = None):
        """Dán ảnh (RGBA) theo đơn vị thiết kế; giữ tỉ lệ nếu chỉ có w hoặc h."""
        if w is None and h is None:
            w, h = im.width / self.s, im.height / self.s
        elif h is None:
            h = w * im.height / im.width
        elif w is None:
            w = h * im.width / im.height
        wp, hp = self.p(w), self.p(h)
        layer = im.convert("RGBA").resize((wp, hp), Image.LANCZOS)
        if mask is not None:
            layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask.resize((wp, hp), Image.LANCZOS)))
        self.composite(layer, (self.p(x), self.p(y)), opacity)
        return w, h

    # ---- chữ
    @staticmethod
    def nfc(t: str) -> str:
        return unicodedata.normalize("NFC", t)

    def text_w(self, text: str, key: str, size: float, tracking: float = 0.0) -> float:
        f = self.font(key, size)
        text = self.nfc(text)
        w = f.getlength(text) / self.s
        if tracking:
            w += tracking * size * max(0, len(text) - 1)
        return w

    def fit_size(self, text, key, max_w, size, min_size=4.0, tracking=0.0) -> float:
        while size > min_size and self.text_w(text, key, size, tracking) > max_w:
            size *= 0.97
        return size

    def text(self, x, y, text, key="regular", size=12.0, fill="#000000", anchor="ls", tracking=0.0,
             stroke=0.0, stroke_fill=None, opacity=1.0, max_w=None):
        """Vẽ chữ. anchor theo Pillow (mặc định 'ls' = trái-baseline). Trả về bề rộng."""
        text = self.nfc(text)
        if max_w:
            size = self.fit_size(text, key, max_w, size, tracking=tracking)
        f = self.font(key, size)
        tw = self.text_w(text, key, size, tracking)
        # quy về anchor trái để hỗ trợ tracking
        ha, va = anchor[0], anchor[1]
        if ha == "m":
            x -= tw / 2
        elif ha == "r":
            x -= tw
        sp = self.p(stroke)
        asc, desc = f.getmetrics()
        pad = sp + self.p(size)
        wp = self.p(tw) + 2 * pad
        hp = asc + desc + 2 * pad
        mask = Image.new("L", (wp, hp), 0)
        smask = Image.new("L", (wp, hp), 0) if sp else None
        d = ImageDraw.Draw(mask)
        ds = ImageDraw.Draw(smask) if smask is not None else None
        cx = pad
        base = pad + asc
        chunks = [text] if not tracking else list(text)
        for ch in chunks:
            d.text((cx, base), ch, font=f, fill=255, anchor="ls")
            if ds is not None:
                ds.text((cx, base), ch, font=f, fill=255, anchor="ls", stroke_width=sp, stroke_fill=255)
            cx += f.getlength(ch) + (self.p(tracking * size) if tracking else 0)
        # vị trí đích (pixel) của baseline
        bx = self.p(x)
        by = self.p(y)
        if va in ("t", "a"):
            by = self.p(y) + asc
        elif va == "m":
            by = self.p(y) + (asc - desc) // 2
        elif va in ("b", "d"):
            by = self.p(y) - desc
        ox, oy = bx - pad, by - base
        if smask is not None:
            self.paste_masked(make_fill((wp, hp), stroke_fill), smask, (ox, oy), opacity)
        self.paste_masked(make_fill((wp, hp), fill), mask, (ox, oy), opacity)
        return tw

    def text_mask(self, text, key, size, tracking=0.0, stroke=0.0):
        """Trả về (mask L, baseline_offset_px, width_design) để tạo hiệu ứng chữ."""
        text = self.nfc(text)
        f = self.font(key, size)
        tw = self.text_w(text, key, size, tracking)
        sp = self.p(stroke)
        asc, desc = f.getmetrics()
        pad = sp + self.p(size * 0.5)
        wp, hp = self.p(tw) + 2 * pad, asc + desc + 2 * pad
        m = Image.new("L", (wp, hp), 0)
        d = ImageDraw.Draw(m)
        cx = pad
        for ch in ([text] if not tracking else list(text)):
            d.text((cx, pad + asc), ch, font=f, fill=255, anchor="ls", stroke_width=sp, stroke_fill=255)
            cx += f.getlength(ch) + (self.p(tracking * size) if tracking else 0)
        return m, pad, pad + asc, tw

    # ---- rich text có xuống dòng
    def rich(self, x, y, w, text, size=12.0, color="#0a2d74", line_h=1.45, regular="regular", bold="bold",
             colors=None, draw=True, align="left", first_indent=0.0) -> float:
        """Đoạn văn tự xuống dòng với markup (xem parse_rich). y = đỉnh dòng đầu.

        Trả về chiều cao đã dùng (đơn vị thiết kế)."""
        colors = {"normal": color, "bold": color, "red": "#e3262f", "blue": "#1565c0", "grey": "#5b6b82", **(colors or {})}
        keys = {"normal": regular, "bold": bold, "red": bold, "blue": bold, "grey": regular}
        space_w = {k: self.text_w(" ", keys[k], size) for k in keys}
        # 1) xử lý từng đoạn theo '\n'
        lines: list[list[tuple[str, str, bool]]] = []
        for pi, para in enumerate(self.nfc(text).split("\n")):
            groups: list[list[tuple[str, str]]] = []
            pending = True
            for style, seg in parse_rich(para):
                for m in re.finditer(r"\S+|\s+", seg):
                    tok = m.group()
                    if tok.isspace():
                        pending = True
                        continue
                    if pending or not groups:
                        groups.append([])
                    groups[-1].append((style, tok))
                    pending = False
            lines.append([])
            cur = first_indent if pi == 0 else 0.0
            for g in groups:
                gw = sum(self.text_w(wd, keys[st], size) for st, wd in g)
                spw = space_w[g[0][0]] if lines[-1] else 0
                if lines[-1] and cur + spw + gw > w:
                    lines.append([])
                    cur, spw = 0.0, 0
                for k, (st, wd) in enumerate(g):
                    lines[-1].append((st, wd, k == 0 and len(lines[-1]) > 0))
                cur += spw + gw
        lh = size * line_h
        if draw:
            for i, ln in enumerate(lines):
                lw = sum(self.text_w(wd, keys[st], size) + (space_w[st] if sb else 0) for st, wd, sb in ln)
                cx = x + (first_indent if i == 0 else 0)
                if align == "center":
                    cx = x + (w - lw) / 2
                elif align == "right":
                    cx = x + w - lw
                by = y + i * lh + lh / 2 + size * 0.34
                for st, wd, sb in ln:
                    if sb:
                        cx += space_w[st]
                    cx += self.text(cx, by, wd, keys[st], size, colors[st])
        return len(lines) * lh


def soft_mask(size_px: tuple[int, int], kind: str = "rect", feather: float = 0.08,
              sides: str = "lrtb") -> Image.Image:
    """Mặt nạ mềm cho ảnh dán: kind=rect|ellipse; feather theo tỉ lệ cạnh ngắn."""
    w, h = size_px
    f = max(1, int(min(w, h) * feather))
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    if kind == "ellipse":
        d.ellipse((f, f, w - f, h - f), fill=255)
        return m.filter(ImageFilter.GaussianBlur(f / 2))
    l = f if "l" in sides else -2 * f
    r = f if "r" in sides else -2 * f
    t = f if "t" in sides else -2 * f
    b = f if "b" in sides else -2 * f
    d.rectangle((l, t, w - r, h - b), fill=255)
    return m.filter(ImageFilter.GaussianBlur(f / 2))


def fade_mask(size_px: tuple[int, int], direction: str = "left", start: float = 0.0, end: float = 0.35) -> Image.Image:
    """Mặt nạ mờ dần tuyến tính theo một hướng (left = trái trong suốt → phải đặc)."""
    w, h = size_px
    n = 256
    strip = Image.new("L", (n, 1))
    vals = []
    for i in range(n):
        t = i / (n - 1)
        v = 0 if t <= start else 255 if t >= end else int(255 * (t - start) / (end - start))
        vals.append(v)
    strip.putdata(vals)
    if direction in ("left", "right"):
        m = strip.resize((w, 1), Image.BILINEAR).resize((w, h))
        return m if direction == "left" else m.transpose(Image.FLIP_LEFT_RIGHT)
    m = strip.resize((h, 1), Image.BILINEAR).rotate(-90, expand=True).resize((w, h))
    return m if direction == "top" else m.transpose(Image.FLIP_TOP_BOTTOM)
