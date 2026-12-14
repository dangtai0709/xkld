"""Sinh 3 ảnh màn hình LED (tỉ lệ 16:9, mặc định 3840×2160 khớp với file gốc).

  * 01_LED_slide1_tong_quan_1920x1080.png
  * 02_LED_slide2_du_hoc_1920x1080.png
  * 03_LED_slide3_xkld_1920x1080.png
"""
from __future__ import annotations

import os

from . import assets, content
from .canvas import Canvas
from .components import (
    BLUE_LABEL, CHECK_BLUE, GREEN, HEADER_BLUE, NAVY, RED, RED_PILL, WHITE,
    brand_header, card_header, check_item, chips, contact_block, glass_card,
    headline, highlight_box, pill, route_box, rule_subtitle, section_label,
    sky_background, skyline, slogan, stat_box, wave_footer,
)
from .icons import icon

W, H = 1920.0, 1080.0


def _led_base(scale: float, rays: bool = True, skyline_y: float = 960.0) -> Canvas:
    c = Canvas(W, H, scale)
    sky_background(c, rays=rays, seed=7)
    skyline(c, 0, W, skyline_y, 150, opacity=0.22, seed=11)
    brand_header(c, 52, 42, logo_h=68, name_size=30, addr_size=18.5, gap=18)
    return c


def _summary_card(c: Canvas, x, y, w, h, badge_fill, badge_icon, cat, country, big, sub1, sub2,
                  cat_color=BLUE_LABEL):
    r = 22
    glass_card(c, x, y, w, h, r, fill=(255, 255, 255, 238), border=WHITE, bw=2.0)
    # Huy hiệu tròn phía trên viền thẻ
    br = 27
    bcx, bcy = x + w / 2, y
    c.circle(bcx, bcy, br + 4, fill=WHITE, outline=(190, 224, 250, 200), width=1.2)
    c.circle(bcx, bcy, br, fill=badge_fill)
    icon(c, badge_icon, bcx, bcy, br * 1.12, WHITE, stroke=2.0)

    cx = x + w / 2
    c.text(cx, y + 54, cat, "extrabold", 15.5, cat_color, anchor="ms", tracking=0.06)
    c.text(cx, y + 90, country, "extrabold", 30, NAVY, anchor="ms", max_w=w - 22)
    c.text(cx, y + 139, big, "anton", 38, RED, anchor="ms", max_w=w - 20)
    c.text(cx, y + 169, sub1, "bold", 15.5, NAVY, anchor="ms", max_w=w - 18)
    c.text(cx, y + 194, sub2, "medium", 13.5, "#475a75", anchor="ms", max_w=w - 16)


def render_slide1(out_path: str, scale: float = 2.0) -> None:
    c = _led_base(scale, rays=True, skyline_y=890.0)

    # Quả địa cầu + máy bay bên phải (vẽ trước pill/headline đề phòng mép sáng chạm)
    globe = assets.load("globe")
    if globe is not None:
        c.image(globe, 1412, 108, w=478)

    # Khối tiêu đề bên trái (căn giữa trong khoảng 0..1280)
    cx = 640
    pill(c, cx, 118, 50, "THÔNG BÁO CHÍNH THỨC  •  PEX VIỆT NAM", 19.5, center=True, tracking=0.04)
    headline(c, cx, 178, "TUYỂN SINH DU HỌC &", 104, max_w=1130)
    headline(c, cx, 290, "XUẤT KHẨU LAO ĐỘNG", 104, max_w=1130)
    rule_subtitle(c, cx, 466, "Hàn Quốc  •  Đài Loan  •  Nhật Bản", 27, line_len=120, gap=24)

    # 4 thẻ tóm tắt
    cards = [
        (("lin", 180, [(0, "#1e88e5"), (1, "#0d47a1")]), "cap", "DU HỌC", "HÀN QUỐC",
         "BAY ĐẾN 90%*", "Không cọc chống trốn", "Đào tạo tiếng tại Nghệ An", BLUE_LABEL),
        (("lin", 180, [(0, "#2997f2"), (1, "#1565c0")]), "book", "DU HỌC", "ĐÀI LOAN",
         content.TW_INTERN, "Thực tập lương ≈ 18–18,5 tr*", "Miễn HP & KTX 6T–1 năm", BLUE_LABEL),
        (("lin", 180, [(0, "#f2453f"), (1, "#c81f25")]), "briefcase", "XKLĐ", "ĐÀI LOAN",
         content.TW_SALARY, content.TW_SALARY_VND_MONTH, "Bay 1 – 2 tháng (đủ HS & PV)", RED),
        (("lin", 180, [(0, "#f2453f"), (1, "#c81f25")]), "helmet", "THỰC TẬP SINH", "NHẬT BẢN",
         content.JP_SALARY, content.JP_SALARY_VND_MONTH, "Hỗ trợ BH sau 3 năm 90–120 tr", RED),
    ]
    cw, ch, gap = 282, 212, 20
    x0 = 52
    for i, args in enumerate(cards):
        _summary_card(c, x0 + i * (cw + gap), 576, cw, ch, *args)

    c.text(646, 816, content.FOOTNOTE_SLIDE1, "semibolditalic", 14.5, BLUE_LABEL, anchor="mm", max_w=1180)

    # Nhóm 5 người phía dưới bên phải (nền sau sóng)
    people = assets.load("people")
    if people is not None:
        c.image(people, 1245, 512, w=675)

    wave_footer(c, top=874, body_top=906)
    contact_block(c, 52, 978, scale=0.98)
    slogan(c, 1340, 996, 42)
    c.img.convert("RGB").save(out_path, optimize=True)


def _top_right_new_badge(c: Canvas) -> None:
    txt = "THÔNG BÁO MỚI"
    sz = 21.0
    h = 50.0
    pad = h * 0.52
    w = pad * 2 + c.text_w(txt, "extrabold", sz, 0.03) + h * 0.62 + h * 0.2
    pill(c, 1864 - w, 50, h, txt, sz, pad=pad, tracking=0.03)


def render_slide2(out_path: str, scale: float = 2.0) -> None:
    c = _led_base(scale, rays=True, skyline_y=940.0)
    _top_right_new_badge(c)
    headline(c, 960, 112, "THÔNG BÁO TUYỂN SINH DU HỌC", 86, max_w=1720)

    y0, ch, r = 256, 606, 20
    lw, rw = 889, 889
    lx, rx = 54, 975

    # ---- Thẻ 1: Du học Hàn Quốc (không phí du học)
    glass_card(c, lx, y0, lw, ch, r)
    card_header(c, lx, y0, lw, 98, r, "DU HỌC", "HÀN QUỐC", banner=assets.load("banner_kr"),
                tag_size=13.5, title_size=45, pad=30)
    px = lx + 30
    pw = lw - 60
    highlight_box(c, px, y0 + 118, pw, 84, 14, "award", "ƯU ĐIỂM NỔI BẬT",
                  "TỈ LỆ BAY ĐẾN 90%*", "Không yêu cầu cọc chống trốn",
                  "Đào tạo tiếng tại Nghệ An đến khi bay", 13.5, 42, 16, 13.5, big_max_w=460)

    col_w = (pw - 24) / 2
    cy = y0 + 220
    check_item(c, px, cy, col_w, "**Không** yêu cầu cọc chống trốn", 15.5, GREEN)
    check_item(c, px + col_w + 24, cy, col_w, "Tỉ lệ bay đến **90%** (khi đủ hồ sơ & đạt PV)", 15.5, GREEN)
    cy += 34
    check_item(c, px, cy, col_w, "Đào tạo tiếng tại Nghệ An đến khi xuất cảnh", 15.5, GREEN)
    check_item(c, px + col_w + 24, cy, col_w, "Học 1–2 buổi/tuần, còn lại đi làm thêm", 15.5, GREEN)

    section_label(c, px, y0 + 332, pw, "ĐỐI TƯỢNG TUYỂN SINH", 14.5)
    h1 = check_item(c, px, y0 + 354, pw,
                    "Tốt nghiệp THPT, CĐ, ĐH: ≤ 3 năm (du học tiếng), ≤ 5 năm (chuyên ngành CĐ)",
                    15.5, CHECK_BLUE)
    check_item(c, px, y0 + 354 + h1 + 8, pw,
               "Học sinh lớp 12 học tiếng Hàn dự bị • Học bạ THPT từ **6.5** trở lên",
               15.5, CHECK_BLUE)

    section_label(c, px, y0 + 448, pw, "LỘ TRÌNH HỌC TẬP", 14.5)
    bw = (pw - 54) / 2
    route_box(c, px, y0 + 474, bw, 94, 14, "03 – 04 tháng", "Học tiếng Hàn tại Việt Nam", 20, 15.5)
    icon(c, "plane", px + bw + 27, y0 + 521, 26, CHECK_BLUE, stroke=2.0)
    route_box(c, px + bw + 54, y0 + 474, bw, 94, 14, "02 – 03 năm", "Học tại Hàn Quốc (kỳ tháng 3 & 9)", 20, 15.5)

    # ---- Thẻ 2: Du học Đài Loan (không phí du học)
    glass_card(c, rx, y0, rw, ch, r)
    card_header(c, rx, y0, rw, 98, r, "DU HỌC", "ĐÀI LOAN", banner=assets.load("banner_tw"),
                tag_size=13.5, title_size=45, pad=30)
    px2 = rx + 30
    highlight_box(c, px2, y0 + 118, pw, 84, 14, "piggy", "THỰC TẬP HƯỞNG LƯƠNG",
                  content.TW_INTERN_MONTH, content.TW_INTERN_VND,
                  "Đào tạo & miễn KTX tại Nghệ An", 13.5, 42, 16, 13.5, big_max_w=460)

    cy = y0 + 220
    check_item(c, px2, cy, col_w, "Miễn học phí 6 tháng – 1 năm (tùy trường)", 15.5, GREEN)
    check_item(c, px2 + col_w + 24, cy, col_w, "Miễn phí KTX 6 tháng – 1 năm tại trường", 15.5, GREEN)
    cy += 34
    check_item(c, px2, cy, col_w, "Thực tập lương **23.800 TWD**/tháng (≈ 18–18,5 tr)", 15.5, GREEN)
    check_item(c, px2 + col_w + 24, cy, col_w, "Đào tạo tại Nghệ An, miễn KTX đến khi bay", 15.5, GREEN)

    section_label(c, px2, y0 + 332, pw, "ĐIỀU KIỆN TUYỂN SINH", 14.5)
    sw = (pw - 3 * 12) / 4
    stats = [
        ("users", "18 - 26", "Nam, nữ (tuổi)"),
        ("cap", "THPT", "Tốt nghiệp trở lên"),
        ("award", "≥ 6.0", "Điểm học bạ"),
        ("school", "MIỄN KTX", "Tại Nghệ An đến bay"),
    ]
    for i, (ic, val, cap) in enumerate(stats):
        stat_box(c, px2 + i * (sw + 12), y0 + 354, sw, 100, 14, ic, val, cap, 26, 13.5)

    section_label(c, px2, y0 + 478, pw, "CÁC CHUYÊN NGÀNH HỌC", 14.5)
    chips(c, px2, y0 + 498, pw, content.TW_MAJORS_LED, 14.0, h=30, gap=9, row_gap=9)

    c.text(960, 884, content.FOOTNOTE_SLIDE2, "semibolditalic", 14.5, BLUE_LABEL, anchor="mm")
    wave_footer(c, top=920, body_top=952)
    contact_block(c, 52, 1012, scale=0.86)
    slogan(c, 1340, 1022, 40)
    c.img.convert("RGB").save(out_path, optimize=True)


def render_slide3(out_path: str, scale: float = 2.0) -> None:
    c = _led_base(scale, rays=True, skyline_y=940.0)
    _top_right_new_badge(c)
    headline(c, 960, 112, "TUYỂN DỤNG XUẤT KHẨU LAO ĐỘNG", 84, max_w=1740)

    y0, ch, r = 256, 606, 20
    lw, rw = 889, 889
    lx, rx = 54, 975
    pw = lw - 60

    # ---- Thẻ 1: XKLĐ Đài Loan (30.500 TWD)
    glass_card(c, lx, y0, lw, ch, r)
    card_header(c, lx, y0, lw, 98, r, "XUẤT KHẨU LAO ĐỘNG", "ĐÀI LOAN", banner=assets.load("banner_tw"),
                tag_fill=RED_PILL, tag_color=WHITE, tag_size=13.5, title_size=45, pad=30)
    px = lx + 30
    highlight_box(c, px, y0 + 118, pw, 84, 14, "money", "MỨC LƯƠNG / THÁNG",
                  content.TW_SALARY, content.TW_SALARY_VND, "Chưa gồm tiền tăng ca",
                  13.5, 44, 16.5, 13.5, big_max_w=460)

    sw = (pw - 3 * 12) / 4
    tw_stats = [
        ("users", "18 - 49", "Nam, nữ (tuổi)"),
        ("doc", "KHÔNG", "Yêu cầu bằng cấp"),
        ("plane_dep", "1 - 2 THÁNG", "Đủ hồ sơ & đạt PV"),
        ("calendar", "3 NĂM", "HĐ gia hạn lâu dài"),
    ]
    for i, (ic, val, cap) in enumerate(tw_stats):
        stat_box(c, px + i * (sw + 12), y0 + 218, sw, 102, 14, ic, val, cap, 25, 13.5)

    section_label(c, px, y0 + 344, pw, "ĐƠN HÀNG ĐA DẠNG", 14.5)
    used_h = chips(c, px, y0 + 364, pw, content.TW_ORDERS_LED, 13.6, h=29, gap=8, row_gap=8)

    ql_y = y0 + 364 + used_h + 22
    section_label(c, px, ql_y, pw, "QUYỀN LỢI & HỖ TRỢ", 14.5)
    cy = ql_y + 22
    h1 = check_item(c, px, cy, pw, "Thoải mái chọn đơn hàng và địa điểm làm việc; tư vấn trực tiếp tại nhà", 15.5, GREEN)
    check_item(c, px, cy + h1 + 8, pw,
               "Cấp hồ sơ hỗ trợ sau bay **7 – 10 triệu VND** (học phí, hồ sơ, hộ chiếu, khám sức khỏe...)",
               15.5, GREEN)

    # ---- Thẻ 2: Thực tập sinh Nhật Bản
    glass_card(c, rx, y0, rw, ch, r)
    card_header(c, rx, y0, rw, 98, r, "THỰC TẬP SINH", "NHẬT BẢN", banner=assets.load("banner_jp"),
                tag_fill=RED_PILL, tag_color=WHITE, tag_size=13.5, title_size=45, pad=30)
    px2 = rx + 30
    highlight_box(c, px2, y0 + 118, pw, 84, 14, "money", "MỨC LƯƠNG / THÁNG",
                  content.JP_SALARY, content.JP_SALARY_VND, "Chưa gồm tiền tăng ca",
                  13.5, 44, 16.5, 13.5, big_max_w=460)

    jp_stats = [
        ("users", "18 - 45", "Nam, nữ (tuổi)"),
        ("doc", "KHÔNG", "Bằng cấp, kinh nghiệm"),
        ("devices", "TRỰC TIẾP", "Hoặc PV online"),
        ("calendar", "3 NĂM", "HĐ gia hạn lâu dài"),
    ]
    for i, (ic, val, cap) in enumerate(jp_stats):
        stat_box(c, px2 + i * (sw + 12), y0 + 218, sw, 102, 14, ic, val, cap, 25, 13.5)

    section_label(c, px2, y0 + 344, pw, "QUYỀN LỢI & HỖ TRỢ", 14.5)
    jp_benefits = [
        "Miễn phí học tập & rèn luyện tại Nghệ An đến khi bay",
        "Hỗ trợ lấy bảo hiểm sau 3 năm **90 – 120 triệu VND**",
        "Tư vấn, định hướng chọn đơn hàng phù hợp",
        "Cấp hồ sơ sau bay **7 – 15 triệu VND**",
        "Cơ hội gia hạn, chuyển visa dài hạn & bảo lãnh (nếu đủ điều kiện luật Nhật)",
    ]
    cy = y0 + 366
    for b in jp_benefits:
        bh = check_item(c, px2, cy, pw, b, 15.2, GREEN, line_h=1.35)
        cy += bh + 6

    dh_y = cy + 12
    section_label(c, px2, dh_y, pw, "ĐƠN HÀNG ĐA DẠNG", 14.5)
    chips(c, px2, dh_y + 20, pw, content.JP_ORDERS_LED, 13.6, h=29, gap=8, row_gap=8)

    c.text(960, 884, content.FOOTNOTE_SLIDE3, "semibolditalic", 14.5, BLUE_LABEL, anchor="mm")
    wave_footer(c, top=920, body_top=952)
    contact_block(c, 52, 1012, scale=0.86)

    # Khối hỗ trợ vay vốn bên phải chân trang Slide 3
    lx_b, ly_b, lw_b, lh_b = 1272, 972, 592, 78
    c.rrect(lx_b, ly_b, lw_b, lh_b, 16, fill=(7, 36, 94, 180), outline=(110, 165, 235, 170), width=1.4)
    icon(c, "hand_coins", lx_b + 42, ly_b + lh_b / 2, 42, "#ffd54a", stroke=1.8)
    c.rich(lx_b + 80, ly_b + 13, lw_b - 96,
           "Hỗ trợ cấp hồ sơ vay vốn **70 – 99 triệu VND**\ncho hộ nghèo, cận nghèo, dân tộc thiểu số",
           18.0, WHITE, line_h=1.32, colors={"bold": "#ffd54a"})
    c.img.convert("RGB").save(out_path, optimize=True)
