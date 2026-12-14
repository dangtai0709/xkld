"""Các thành phần thiết kế dùng chung (header, tiêu đề 3D, thẻ, ô giá, chip, bảng, footer...).

Tất cả hàm nhận ``Canvas`` và toạ độ theo đơn vị thiết kế của canvas đó.
"""
from __future__ import annotations

import math
import random

from PIL import Image, ImageChops, ImageFilter

from . import assets, content
from .canvas import Canvas, linear_gradient, make_fill, rgb, with_alpha
from .icons import icon

# ------------------------------------------------------------------ bảng màu
NAVY = "#0a2d74"
NAVY_DARK = "#08296c"
BLUE = "#1565c0"
BLUE_MID = "#1670cb"
BLUE_LABEL = "#0d47a1"
RED = "#e3262f"
GOLD_TXT = "#8a5a00"
YELLOW = "#ffd54a"
YELLOW_BG = "#fffbe9"
GREEN = "#13a043"
CHECK_BLUE = "#1e88e5"
GREY = "#5b6b82"
WHITE = "#ffffff"
CHIP_BG = "#e6f4ff"
CHIP_BORDER = "#9fd3fb"
CARD_BG = (240, 249, 255, 222)
STAT_BG = "#f1f8ff"
STAT_BORDER = "#cfe6fb"
PHONE_YELLOW = "#ffd23f"

TITLE_FILL = ("lin", 180, [(0, "#2f7ae0"), (0.55, "#1452b8"), (1, "#0b3690")])
HEADER_BLUE = ("lin", 90, [(0, "#0d47a1"), (0.6, "#1670cb"), (1, "#2a8fe0")])
HEADER_RED = ("lin", 90, [(0, "#0d3584"), (0.45, "#8e1531"), (1, "#b8203a")])
HEADER_STANDEE_RED = ("lin", 90, [(0, "#0b2e72"), (0.55, "#423a82"), (0.85, "#b8203a"), (1, "#d92638")])
RED_PILL = ("lin", 180, [(0, "#f2453f"), (1, "#c81f25")])
YELLOW_PILL = ("lin", 180, [(0, "#ffe27a"), (1, "#ffc928")])
ORANGE_ICON = ("lin", 135, [(0, "#ffc23a"), (1, "#f39c12")])


# ------------------------------------------------------------------ nền trời
def sky_background(c: Canvas, top="#86d0f8", bottom="#d9f2fd", glow_center=(0.42, 0.55), glow_r=(0.75, 0.62),
                   rays=True, seed=7):
    """Nền gradient xanh trời + quầng sáng trắng + tia sáng chéo mềm."""
    W, H = c.img.size
    c.img.alpha_composite(linear_gradient((W, H), [(0, top), (0.55, "#bfe7fb"), (1, bottom)], 170))
    # tối nhẹ góc phải trên
    c.composite(linear_gradient((W, H), [(0, (90, 185, 240, 0)), (1, (90, 185, 240, 110))], 60))
    # quầng sáng trắng
    gw, gh = int(W * glow_r[0] * 2), int(H * glow_r[1] * 2)
    glow = Image.new("L", (400, 400), 0)
    from PIL import ImageDraw

    ImageDraw.Draw(glow).ellipse((60, 60, 340, 340), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(55)).resize((gw, gh), Image.BICUBIC)
    layer = Image.new("RGBA", (gw, gh), (245, 252, 255, 255))
    layer.putalpha(glow.point(lambda v: int(v * 0.92)))
    c.composite(layer, (int(W * glow_center[0] - gw / 2), int(H * glow_center[1] - gh / 2)))
    if rays:
        rnd = random.Random(seed)
        for i in range(5):
            x0 = c.W * (0.45 + 0.12 * i + rnd.uniform(-0.03, 0.03))
            wdt = c.W * rnd.uniform(0.03, 0.07)
            c.polygon([(x0, 0), (x0 + wdt, 0), (x0 + wdt - c.H * 0.55, c.H), (x0 - c.H * 0.55, c.H)],
                      (255, 255, 255, 255), opacity=rnd.uniform(0.07, 0.13), blur=c.W * 0.006)


def skyline(c: Canvas, x0, x1, base_y, max_h, color=(150, 205, 238, 255), opacity=0.35, seed=3, min_w=None,
            max_w=None):
    """Bóng toà nhà thành phố mờ (vẽ thủ tục, có seed để tái lập)."""
    rnd = random.Random(seed)
    min_w = min_w or max_h * 0.12
    max_w = max_w or max_h * 0.32
    layer = Canvas(c.W, c.H, c.s, bg=(0, 0, 0, 0))
    x = x0
    while x < x1:
        w = rnd.uniform(min_w, max_w)
        h = max_h * rnd.uniform(0.25, 1.0)
        top = base_y - h
        layer.rrect(x, top, w, h, 0, fill=color)
        r = rnd.random()
        if r < 0.25:  # tháp nhọn
            layer.polygon([(x + w * 0.35, top), (x + w * 0.5, top - h * 0.18), (x + w * 0.65, top)], color)
        elif r < 0.45:  # bậc
            layer.rrect(x + w * 0.2, top - h * 0.1, w * 0.6, h * 0.1, 0, fill=color)
        if rnd.random() < 0.6:  # cửa sổ sáng
            for yy in range(int(top + 6), int(base_y - 4), 9):
                layer.rrect(x + w * 0.18, yy, w * 0.64, 2.2, 0, fill=(255, 255, 255, 70))
        x += w + rnd.uniform(-w * 0.15, w * 0.25)
    c.composite(layer.img, (0, 0), opacity)


# ------------------------------------------------------------------ header
def logo(c: Canvas, x, y, h):
    im = assets.load("logo")
    if im is not None:
        c.image(im, x, y, h=h)
        return h * im.width / im.height
    # dự phòng: logo vector đơn giản
    c.text(x, y + h * 0.7, "PE", "anton", h * 0.8, "#2bb24c")
    c.text(x + h * 0.9, y + h * 0.7, "X", "anton", h * 0.8, "#1e6fd9")
    c.text(x + h * 0.05, y + h, "VIỆT NAM", "bold", h * 0.16, RED, tracking=0.25)
    return h * 2.4


def brand_header(c: Canvas, x, y, logo_h, name_size, addr_size, gap=None, name_color=NAVY, addr_color="#274f8e",
                 divider_color=(31, 95, 174, 150)):
    """Logo | Tên công ty + địa chỉ. (x, y) = góc trên trái logo."""
    lw = logo(c, x, y, logo_h)
    gap = gap if gap is not None else logo_h * 0.22
    dx = x + lw + gap
    c.rrect(dx, y + logo_h * 0.06, max(1.2, logo_h * 0.022), logo_h * 0.82, 0, fill=divider_color)
    tx = dx + gap * 0.95
    c.text(tx, y + logo_h * 0.38, content.COMPANY, "bold", name_size, name_color)
    icon(c, "pin", tx + addr_size * 0.45, y + logo_h * 0.665, addr_size * 1.05, RED, stroke=2.3)
    c.text(tx + addr_size * 1.15, y + logo_h * 0.72, content.ADDRESS, "medium", addr_size, addr_color)


def pill(c: Canvas, x, y, h, text, size, fill=RED_PILL, color=WHITE, key="extrabold", icon_name="sparkle",
         pad=None, border=(255, 140, 130, 255), tracking=0.02, shadow=True, center=False, icon_color="#ffe27a"):
    """Viên thuốc chữ (badge). Nếu center=True thì x là tâm. Trả về bề rộng."""
    pad = pad if pad is not None else h * 0.55
    tw = c.text_w(text, key, size, tracking)
    iw = h * 0.62 if icon_name else 0
    w = pad * 2 + tw + (iw + h * 0.2 if icon_name else 0)
    if center:
        x -= w / 2
    c.rrect(x, y, w, h, h / 2, fill=fill, outline=border, width=max(0.8, h * 0.035),
            shadow=dict(color="#7a0d10", opacity=0.25, blur=h * 0.18, dy=h * 0.08) if shadow else None)
    cx = x + pad
    if icon_name:
        icon(c, icon_name, cx + iw / 2, y + h / 2, iw, icon_color, stroke=2)
        cx += iw + h * 0.2
    c.text(cx, y + h / 2, text, key, size, color, anchor="lm", tracking=tracking)
    return w


def headline(c: Canvas, cx, top, text, size, fill=TITLE_FILL, outer="#ffc928", inner=WHITE, extrude="#0a2a6b",
             outer_w=None, inner_w=None, depth=None, max_w=None):
    """Tiêu đề Anton kiểu sticker 3D: viền vàng ngoài, viền trắng trong, khối đổ bóng navy.

    (cx, top) = tâm ngang và đỉnh dòng (theo ascent). Trả về (width, height)."""
    if max_w:
        size = c.fit_size(text, "anton", max_w, size)
    outer_w = outer_w if outer_w is not None else size * 0.085
    inner_w = inner_w if inner_w is not None else size * 0.045
    depth = depth if depth is not None else size * 0.07
    m_fill, pad, base_px, tw = c.text_mask(text, "anton", size)
    m_out, pad2, base2, _ = c.text_mask(text, "anton", size, stroke=outer_w)
    m_in, pad3, base3, _ = c.text_mask(text, "anton", size, stroke=inner_w)
    # căn tất cả về cùng gốc (pad khác nhau)
    def at(m, p):
        return (c.p(cx - tw / 2) - p, c.p(top) + 0 - p)

    f = c.font("anton", size)
    # khối đùn (extrusion) – nhiều lớp lệch dần
    steps = max(2, int(c.p(depth)))
    ext = Image.new("L", (m_out.width + steps, m_out.height + steps), 0)
    for k in range(0, steps + 1, max(1, steps // 12)):
        ext.paste(m_out, (int(k * 0.55), k), m_out)
    c.paste_masked(make_fill(ext.size, extrude), ext, at(m_out, pad2))
    # bóng mờ phía dưới
    sh = ext.filter(ImageFilter.GaussianBlur(max(1, c.p(size * 0.05))))
    c.paste_masked(make_fill(sh.size, (5, 30, 80, 255)), sh, (at(m_out, pad2)[0], at(m_out, pad2)[1] + c.p(size * 0.04)),
                   opacity=0.35)
    c.paste_masked(make_fill(m_out.size, ("lin", 180, [(0, "#ffe066"), (1, outer)])), m_out, at(m_out, pad2))
    c.paste_masked(make_fill(m_in.size, inner), m_in, at(m_in, pad3))
    c.paste_masked(make_fill(m_fill.size, fill), m_fill, at(m_fill, pad))
    asc, desc = f.getmetrics()
    return tw, asc / c.s


def rule_subtitle(c: Canvas, cx, y, text, size, color=BLUE_LABEL, key="bolditalic", line_len=None, gap=None,
                  line_color=(21, 101, 192, 200)):
    """Dòng phụ đề nghiêng có 2 gạch ngang hai bên. y = đường giữa."""
    tw = c.text_w(text, key, size)
    c.text(cx, y, text, key, size, color, anchor="mm")
    line_len = line_len if line_len is not None else size * 4.5
    gap = gap if gap is not None else size * 0.9
    lw = max(1.0, size * 0.09)
    c.rrect(cx - tw / 2 - gap - line_len, y - lw / 2, line_len, lw, 0, fill=("lin", 90, [(0, (21, 101, 192, 0)), (1, line_color)]))
    c.rrect(cx + tw / 2 + gap, y - lw / 2, line_len, lw, 0, fill=("lin", 90, [(0, line_color), (1, (21, 101, 192, 0))]))


# ------------------------------------------------------------------ thẻ & ô
def glass_card(c: Canvas, x, y, w, h, r, fill=CARD_BG, border=WHITE, bw=2.0, shadow=True):
    c.rrect(x, y, w, h, r, fill=fill, outline=border, width=bw,
            shadow=dict(color="#0b4a8a", opacity=0.16, blur=r * 0.9, dy=r * 0.35) if shadow else None)


def card_header(c: Canvas, x, y, w, h, r, tag, title, banner=None, fill=HEADER_BLUE, tag_fill=YELLOW_PILL,
                tag_color=NAVY, tag_size=None, title_size=None, pad=None, tag_tracking=0.06, right_badge=None,
                title_key="anton", banner_opacity=1.0):
    """Dải đầu thẻ: gradient + ảnh banner mờ trái + tag + tiêu đề Anton trắng.

    Chỉ bo 2 góc trên. right_badge = (text, fill, color) – nhãn vàng góc phải (A4)."""
    wp, hp, rp = c.p(w), c.p(h), c.p(r)
    from PIL import ImageDraw

    m = Image.new("L", (wp * 2, hp * 2), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((0, 0, wp * 2 - 1, hp * 2 + rp * 4), radius=rp * 2, fill=255)
    m = m.resize((wp, hp), Image.LANCZOS)
    layer = make_fill((wp, hp), fill).copy()
    if banner is not None:
        bh = hp
        bw_ = int(banner.width * bh / banner.height)
        b = banner.resize((bw_, bh), Image.LANCZOS)
        if banner_opacity < 1.0:
            a = b.getchannel("A").point(lambda v: int(v * banner_opacity))
            b.putalpha(a)
        layer.alpha_composite(b, (wp - bw_, 0)) if bw_ <= wp else layer.alpha_composite(b.crop((bw_ - wp, 0, bw_, bh)))
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), m))
    c.composite(layer, (c.p(x), c.p(y)))
    pad = pad if pad is not None else h * 0.3
    tag_size = tag_size or h * 0.155
    th = tag_size * 1.55
    title_size = title_size or h * 0.45
    if tag:
        pill(c, x + pad, y + h * 0.11, th, tag, tag_size, fill=tag_fill, color=tag_color, key="extrabold",
             icon_name=None, pad=th * 0.5, border=None, tracking=tag_tracking, shadow=False)
        c.text(x + pad, y + h * 0.89, title, title_key, title_size, WHITE)
    else:
        c.text(x + pad, y + h * 0.53, title, title_key, title_size, WHITE, anchor="lm")
    if right_badge:
        txt, bfill, bcol = right_badge
        bs = h * 0.175
        bh_p = bs * 1.85
        bwid = c.text_w(txt, "extrabold", bs) + bs * 1.6
        pill(c, x + w - pad * 0.7 - bwid, y + (h - bh_p) / 2, bh_p, txt, bs, fill=bfill, color=bcol,
             key="extrabold", icon_name=None, pad=bs * 0.8, border=None, tracking=0.02, shadow=False)


def program_section_header(c: Canvas, x, y, w, h, r, icon_name, label, title, fill=HEADER_BLUE,
                           icon_size=None, label_size=None, title_size=None):
    """Dải đầu chương trình (Standee): icon hộp mờ + nhãn nhỏ + tiêu đề lớn Anton."""
    wp, hp, rp = c.p(w), c.p(h), c.p(r)
    from PIL import ImageDraw

    m = Image.new("L", (wp * 2, hp * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, wp * 2 - 1, hp * 2 + rp * 4), radius=rp * 2, fill=255)
    m = m.resize((wp, hp), Image.LANCZOS)
    layer = make_fill((wp, hp), fill).copy()
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), m))
    c.composite(layer, (c.p(x), c.p(y)))

    pad = h * 0.22
    box = h * 0.56
    bx, by = x + pad, y + (h - box) / 2
    c.rrect(bx, by, box, box, box * 0.24, fill=(255, 255, 255, 38), outline=(255, 255, 255, 95), width=1.6)
    icon(c, icon_name, bx + box / 2, by + box / 2, icon_size or box * 0.58, "#ffe27a", stroke=2.0)

    tx = bx + box + h * 0.18
    c.text(tx, y + h * 0.28, label, "bold", label_size or h * 0.145, "#bfe6ff", anchor="lm", tracking=0.08)
    c.text(tx, y + h * 0.68, title, "anton", title_size or h * 0.44, WHITE, anchor="lm")


def accent_note_card(c: Canvas, x, y, w, h, r, title, items, accent="#ffc928", title_size=14.0, text_size=11.0,
                     line_h=1.42, accent_w=8.0, pad=18.0):
    """Thẻ trắng có thanh vàng bo theo góc trái + tiêu đề đậm + các đoạn rich text."""
    glass_card(c, x, y, w, h, r, fill=(255, 255, 255, 240), border=WHITE, bw=1.5)
    wp, hp, rp = c.p(w), c.p(h), c.p(r)
    from PIL import ImageDraw

    m = Image.new("L", (wp * 2, hp * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, wp * 2 - 1, hp * 2 + rp * 4), radius=rp * 2, fill=255)
    m = m.resize((wp, hp), Image.LANCZOS)
    bar = Image.new("RGBA", (wp, hp), (0, 0, 0, 0))
    ImageDraw.Draw(bar).rectangle((0, 0, c.p(accent_w), hp), fill=rgb(accent))
    bar.putalpha(ImageChops.multiply(bar.getchannel("A"), m))
    c.composite(bar, (c.p(x), c.p(y)))

    tx = x + pad + accent_w * 0.5
    tw = w - pad * 1.8 - accent_w * 0.5
    cy = y + pad * 0.85
    c.text(tx, cy, title, "extrabold", title_size, NAVY, anchor="lt")
    cy += title_size * 1.55
    for it in items:
        hh = c.rich(tx, cy, tw, it, text_size, NAVY, line_h=line_h)
        cy += hh + text_size * 0.45


def highlight_box(c: Canvas, x, y, w, h, r, icon_name, label, big, right1, right2, label_size, big_size,
                  r1_size, r2_size, icon_r=None, big_color=RED, big_max_w=None):
    """Ô vàng nổi bật (thay cho ô giá trong bản gốc)."""
    c.rrect(x, y, w, h, r, fill=YELLOW_BG, outline=YELLOW, width=max(1.0, h * 0.023))
    icon_r = icon_r or h * 0.3
    icx = x + h * 0.48
    c.circle(icx, y + h / 2, icon_r, fill=ORANGE_ICON)
    icon(c, icon_name, icx, y + h / 2, icon_r * 1.15, NAVY, stroke=2.2)
    tx = icx + icon_r + h * 0.22
    c.text(tx, y + h * 0.28, label, "extrabold", label_size * 0.94, GOLD_TXT, tracking=0.04)
    c.text(tx, y + h * 0.83, big, "anton", big_size * 0.9, big_color, max_w=big_max_w)
    rx = x + w - h * 0.15
    if right1:
        c.text(rx, y + h * 0.45, right1, "bold", r1_size, NAVY, anchor="rs")
    if right2:
        c.text(rx, y + h * 0.7, right2, "medium", r2_size, GREY, anchor="rs")


def check_item(c: Canvas, x, y, w, text, size, color=GREEN, line_h=1.4, text_color=NAVY, icon_size=None,
               draw=True):
    """Gạch đầu dòng có icon check tròn. y = đỉnh. Trả về chiều cao."""
    icon_size = icon_size or size * 1.12
    gap = size * 0.55
    hh = c.rich(x + icon_size + gap, y, w - icon_size - gap, text, size, text_color, line_h=line_h, draw=draw)
    if draw:
        icon(c, "check_circle", x + icon_size / 2, y + size * line_h / 2, icon_size, color, stroke=2.2)
    return hh


def section_label(c: Canvas, x, y, w, text, size, color=BLUE_MID, line=True):
    """Tiêu đề mục chữ hoa + đường kẻ mờ. y = đường giữa."""
    tw = c.text(x, y, text, "extrabold", size, color, anchor="lm", tracking=0.08)
    if line:
        lx = x + tw + size * 0.8
        lw = max(1.0, size * 0.1)
        c.rrect(lx, y - lw / 2, max(0, x + w - lx), lw, 0,
                fill=("lin", 90, [(0, (22, 112, 203, 170)), (1, (22, 112, 203, 0))]))


def stat_box(c: Canvas, x, y, w, h, r, icon_name, value, caption, value_size, cap_size, icon_size=None):
    c.rrect(x, y, w, h, r, fill=STAT_BG, outline=STAT_BORDER, width=max(0.8, h * 0.012))
    icon_size = icon_size or h * 0.24
    cx = x + w / 2
    icon(c, icon_name, cx, y + h * 0.24, icon_size, BLUE, stroke=1.8)
    c.text(cx, y + h * 0.62, value, "anton", value_size, RED, anchor="ms", max_w=w * 0.9)
    c.text(cx, y + h * 0.84, caption, "semibold", cap_size, NAVY, anchor="ms", max_w=w * 0.92)


def chips(c: Canvas, x, y, w, items, size, h=None, gap=None, row_gap=None, fill=CHIP_BG, border=CHIP_BORDER,
          color=BLUE_LABEL, key="semibold", pad=None, draw=True):
    """Dãy chip tự xuống hàng. Trả về chiều cao."""
    h = h or size * 1.95
    gap = gap if gap is not None else size * 0.55
    row_gap = row_gap if row_gap is not None else size * 0.55
    pad = pad if pad is not None else size * 0.85
    cx, cy = x, y
    for it in items:
        cw = c.text_w(it, key, size) + 2 * pad
        if cx > x and cx + cw > x + w:
            cx = x
            cy += h + row_gap
        if draw:
            c.rrect(cx, cy, cw, h, h / 2, fill=fill, outline=border, width=max(0.8, size * 0.07))
            c.text(cx + cw / 2, cy + h / 2, it, key, size, color, anchor="mm")
        cx += cw + gap
    return cy + h - y


def route_box(c: Canvas, x, y, w, h, r, big, small, big_size, small_size):
    c.rrect(x, y, w, h, r, fill=(255, 255, 255, 170), outline=STAT_BORDER, width=1.2)
    c.text(x + h * 0.32, y + h * 0.42, big, "bold", big_size, RED)
    c.text(x + h * 0.32, y + h * 0.78, small, "medium", small_size, NAVY)


def table(c: Canvas, x, y, col_w, header, rows, size, head_h, row_h, red_first_rows=(), line_h=1.38,
          head_fill=("lin", 90, [(0, "#0d47a1"), (1, "#1565c0")]), first_col_bold=True):
    """Bảng so sánh. rows: list[list[str]]. Tự nở chiều cao hàng nếu chữ dài. Trả về tổng chiều cao."""
    W = sum(col_w)
    c.rrect(x, y, W, head_h, 0, fill=head_fill)
    cx = x
    for i, hd in enumerate(header):
        c.text(cx + size * 0.75, y + head_h / 2, hd, "bold", size, WHITE, anchor="lm")
        cx += col_w[i]
    cy = y + head_h
    for ri, row in enumerate(rows):
        ths = []
        for ci, cell in enumerate(row):
            key = "bold" if (ci == 0 and first_col_bold) or (ri in red_first_rows and ci > 0) else "regular"
            if ri in red_first_rows and ci > 0:
                key = "semibold"
            ths.append(c.rich(0, 0, col_w[ci] - size * 1.4, cell, size, NAVY, line_h=line_h,
                              regular=key, bold="bold", draw=False))
        rh = max(row_h, max(ths) + size * 1.1)
        c.rrect(x, cy, W, rh, 0, fill="#f4f9ff" if ri % 2 == 0 else "#ffffff")
        cx = x
        for ci, cell in enumerate(row):
            red = ri in red_first_rows and ci == 0
            key = "bold" if (ci == 0 and first_col_bold) or (ri in red_first_rows and ci > 0) else "regular"
            if ri in red_first_rows and ci > 0:
                key = "semibold"
            col = RED if red else NAVY
            c.rich(cx + size * 0.75, cy + (rh - ths[ci]) / 2, col_w[ci] - size * 1.4, cell, size, col,
                   line_h=line_h, regular=key, bold="bold")
            cx += col_w[ci]
        cy += rh
        c.rrect(x, cy - 0.6, W, 1.2, 0, fill=(170, 200, 230, 255))
    # đường dọc
    cx = x
    for wcol in col_w[:-1]:
        cx += wcol
        c.rrect(cx - 0.6, y + head_h, 1.2, cy - y - head_h, 0, fill=(200, 222, 243, 255))
    c.rrect(x, y, W, cy - y, 0, outline=(190, 215, 240, 255), width=1.2)
    return cy - y


def comparison_table_card(c: Canvas, x, y, w, r, title, header, rows, col_ratios, size, head_h, row_h,
                          red_first_rows=(), pad=None, title_size=None, line_h=1.35):
    """Thẻ trắng bo góc chứa tiêu đề + bảng so sánh 4 chương trình."""
    pad = pad if pad is not None else size * 1.1
    title_size = title_size or size * 1.28
    tw = w - pad * 2
    col_w = [tw * ratio for ratio in col_ratios]
    # tính chiều cao tổng trước để vẽ thẻ nền vừa khít
    total_rows_h = 0.0
    for ri, row in enumerate(rows):
        ths = []
        for ci, cell in enumerate(row):
            key = "bold" if ci == 0 or (ri in red_first_rows and ci > 0) else "regular"
            if ri in red_first_rows and ci > 0:
                key = "semibold"
            ths.append(c.rich(0, 0, col_w[ci] - size * 1.4, cell, size, NAVY, line_h=line_h,
                              regular=key, bold="bold", draw=False))
        total_rows_h += max(row_h, max(ths) + size * 1.1)
    title_band = pad * 0.8 + title_size * 1.5
    card_h = title_band + head_h + total_rows_h + pad * 0.9
    glass_card(c, x, y, w, card_h, r, fill=(255, 255, 255, 244), border=WHITE, bw=1.8)
    icx = x + pad + title_size * 0.55
    icy = y + pad * 0.8 + title_size * 0.55
    icon(c, "ribbon", icx, icy, title_size * 1.25, BLUE, stroke=2.0)
    c.text(icx + title_size * 0.95, icy, title, "extrabold", title_size, NAVY, anchor="lm", tracking=0.03)
    table(c, x + pad, y + title_band, col_w, header, rows, size, head_h, row_h,
          red_first_rows=red_first_rows, line_h=line_h)
    return card_h


def feature_tile(c: Canvas, x, y, w, h, r, icon_name, icon_fill, title, sub, title_size, sub_size, vertical=False):
    c.rrect(x, y, w, h, r, fill=(255, 255, 255, 235), outline=WHITE, width=1.5,
            shadow=dict(color="#0b4a8a", opacity=0.12, blur=r, dy=r * 0.3))
    if vertical:
        ir = h * 0.17
        icx, icy = x + w / 2, y + h * 0.27
        c.circle(icx, icy, ir, fill=icon_fill)
        icon(c, icon_name, icx, icy, ir * 1.1, WHITE, stroke=2.2)
        yy = y + h * 0.56
        hh = c.rich(x + w * 0.08, yy, w * 0.84, f"**{title}**", title_size, NAVY, line_h=1.2, align="center",
                    regular="extrabold", bold="extrabold")
        c.rich(x + w * 0.08, yy + hh + h * 0.02, w * 0.84, sub, sub_size, GREY, line_h=1.3, align="center",
               regular="medium")
    else:
        ir = h * 0.3
        icx, icy = x + h * 0.48, y + h / 2
        c.circle(icx, icy, ir, fill=icon_fill)
        icon(c, icon_name, icx, icy, ir * 1.1, WHITE, stroke=2.2)
        tx = icx + ir + h * 0.2
        c.text(tx, y + h * 0.45, title, "bold", title_size, NAVY, max_w=x + w - tx - h * 0.1)
        c.text(tx, y + h * 0.72, sub, "medium", sub_size, GREY, max_w=x + w - tx - h * 0.1)


# ------------------------------------------------------------------ footer
def _wave(x0, x1, base, amp, phase, freq=1.0, n=80):
    return [(x0 + (x1 - x0) * i / n, base + amp * math.sin(math.pi * freq * i / n + phase)) for i in range(n + 1)]


def wave_footer(c: Canvas, top, body_top=None, tilt=-0.02):
    """Sóng chân trang: dải xanh nhạt, dải vàng, viền trắng, khối navy.

    top = cao độ (đơn vị thiết kế) nơi sóng bắt đầu; body_top = nơi khối navy đặc bắt đầu."""
    W, H = c.W, c.H
    k = W / 1920.0
    body_top = body_top if body_top is not None else top + 60 * k

    def curve(y_left, y_right, sag):
        pts = []
        n = 90
        for i in range(n + 1):
            t = i / n
            y = y_left + (y_right - y_left) * t + sag * math.sin(math.pi * t)
            pts.append((W * t, y))
        return pts

    # dải xanh nhạt trong suốt phía trên
    a = curve(top - 18 * k, top - 52 * k, 26 * k)
    c.polygon(a + [(W, H), (0, H)], ("lin", 90, [(0, (150, 215, 248, 150)), (1, (120, 200, 245, 120))]))
    # đường trắng mảnh
    c.polyline(curve(top - 4 * k, top - 36 * k, 26 * k), (255, 255, 255, 230), width=3.2 * k)
    # dải vàng
    yv = curve(top + 6 * k, top - 24 * k, 30 * k)
    c.polygon(yv + [(W, H), (0, H)], ("lin", 90, [(0, "#fde68a"), (0.45, "#f9c934"), (1, "#f5b21b")]))
    # dải xanh sáng mỏng
    b = curve(body_top - 22 * k, top + 14 * k, 34 * k)
    c.polygon(b + [(W, H), (0, H)], ("lin", 90, [(0, "#2a8fe6"), (1, "#1c76d6")]))
    # thân navy
    nb = curve(body_top - 10 * k, top + 26 * k, 36 * k)
    c.polygon(nb + [(W, H), (0, H)], ("lin", 120, [(0, "#0d48a3"), (0.6, "#0b3c95"), (1, "#08296c")]))


def contact_block(c: Canvas, x, cy, scale=1.0, label_color="#bfe6ff", name_color=WHITE):
    """Khối liên hệ: vòng tròn điện thoại vàng + nhãn + 'A. Huy:' + số điện thoại Anton vàng.

    x = mép trái vòng tròn, cy = tâm dọc của khối. Trả về bề rộng."""
    s = scale
    r = 44 * s
    ccx = x + r
    c.circle(ccx, cy, r + 6 * s, fill=(255, 255, 255, 60))
    c.circle(ccx, cy, r, fill=("lin", 160, [(0, "#ffe27a"), (1, "#f5b301")]),
             outline=(80, 110, 160, 255), width=3.2 * s)
    icon(c, "phone", ccx, cy, r * 1.05, NAVY, stroke=2.1)
    tx = ccx + r + 18 * s
    c.text(tx, cy - 26 * s, content.CONTACT_LABEL, "semibold", 21 * s, label_color, anchor="lm", tracking=0.09)
    nw = c.text(tx, cy + 42 * s, content.CONTACT_NAME, "bold", 31 * s, name_color)
    c.text(tx + nw + 12 * s, cy + 44 * s, content.PHONE, "anton", 66 * s,
           ("lin", 180, [(0, "#ffe680"), (1, "#ffc21a")]))
    return tx + nw + 12 * s + c.text_w(content.PHONE, "anton", 66 * s) - x


def slogan(c: Canvas, cx, cy, size, color="#f3f8ff"):
    c.text(cx, cy, content.SLOGAN, "script", size, color, anchor="mm")
