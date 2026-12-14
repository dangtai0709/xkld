"""Sinh 4 ảnh thông báo khổ A4 (2481×3509 px @ 300 DPI).

  * 05_THONG_BAO_A4_du_hoc.png / 05_THONG_BAO_A4_du_hoc_2026.png
  * 06_THONG_BAO_A4_xkld.png   / 06_THONG_BAO_A4_xkld_2026.png
"""
from __future__ import annotations

from PIL import Image, ImageChops, ImageDraw

from . import assets, content
from .canvas import Canvas
from .components import (
    CHECK_BLUE, GREEN, HEADER_BLUE, HEADER_RED, HEADER_STANDEE_RED, NAVY, RED,
    RED_PILL, WHITE, YELLOW_PILL,
    accent_note_card, brand_header, card_header, check_item, chips,
    comparison_table_card, contact_block, feature_tile, glass_card, headline,
    highlight_box, pill, program_section_header, rule_subtitle, section_label,
    sky_background, skyline, slogan, wave_footer,
)
from .icons import icon

# Hệ toạ độ thiết kế 1/2 kích thước thật (2481×3509 ở scale=2.0)
W, H = 1240.5, 1754.5


def _header_people(c: Canvas, card_x: float, card_y: float, card_w: float, card_h: float, card_r: float) -> None:
    """Dán ảnh 5 người vào góc phải thẻ header trắng và cắt vừa khít theo bo góc thẻ."""
    people = assets.load("people")
    if people is None:
        return
    # Cắt phần trên (từ thắt lưng trở lên) giống bố cục bản gốc A4
    cropped = people.crop((0, 0, people.width, int(people.height * 0.88)))
    ph = card_h - 14.0
    pw = ph * cropped.width / cropped.height
    px = card_x + card_w - pw - 16.0
    py = card_y + card_h - ph
    # Mặt nạ bo góc khớp thẻ header trắng
    wp, hp, rp = c.p(card_w), c.p(card_h), c.p(card_r)
    card_mask = Image.new("L", (wp * 2, hp * 2), 0)
    ImageDraw.Draw(card_mask).rounded_rectangle((0, 0, wp * 2 - 1, hp * 2 - 1), radius=rp * 2, fill=255)
    card_mask = card_mask.resize((wp, hp), Image.LANCZOS)

    layer = Image.new("RGBA", (wp, hp), (0, 0, 0, 0))
    res = cropped.resize((c.p(pw), c.p(ph)), Image.LANCZOS)
    layer.alpha_composite(res, (c.p(px - card_x), c.p(py - card_y)))
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), card_mask))
    c.composite(layer, (c.p(card_x), c.p(card_y)))


def _a4_common_shell(c: Canvas, doc_badge: str, title: str, title_size: float, sub: str) -> None:
    sky_background(c, glow_center=(0.45, 0.35), glow_r=(0.82, 0.45), rays=True, seed=13)
    skyline(c, 0, W, 1605, 130, opacity=0.22, seed=29)

    # Thẻ header trắng bo góc
    hx, hy, hw, hh, hr = 37.5, 25.0, 1165.5, 126.0, 18.0
    glass_card(c, hx, hy, hw, hh, hr, fill=(255, 255, 255, 246), border=WHITE, bw=1.5)
    brand_header(c, hx + 20, hy + 26, logo_h=72, name_size=26.0, addr_size=15.0, gap=18)
    _header_people(c, hx, hy, hw, hh, hr)

    # Pill tài liệu + Tiêu đề 3D + Sub
    pill(c, W / 2, 164, 30, doc_badge, 13.5, center=True, tracking=0.04)
    headline(c, W / 2, 194, title, title_size, max_w=1140)
    rule_subtitle(c, W / 2, 284, sub, 15.8, line_len=66, gap=14)


def _a4_bottom_section(c: Canvas, y_start: float, compare_red_rows: tuple[int, ...]) -> None:
    # Bảng so sánh 4 chương trình (không có cột Chi phí)
    tbl_h = comparison_table_card(
        c, 37.5, y_start, 1165.5, 16,
        "BẢNG SO SÁNH NHANH 4 CHƯƠNG TRÌNH",
        content.COMPARE_HEADER, content.COMPARE_ROWS, content.COMPARE_COL_RATIOS,
        size=14.0, head_h=40, row_h=56, red_first_rows=compare_red_rows, pad=18, title_size=18.0,
    )

    # 2 hộp Cam kết & FAQ
    note_y = y_start + tbl_h + 20
    nw = 573.5
    note_h = 204
    accent_note_card(c, 37.5, note_y, nw, note_h, 15, "CAM KẾT CÓ ĐIỀU KIỆN & LƯU Ý",
                     content.A4_COMMITMENTS, title_size=15.5, text_size=13.2, line_h=1.45, accent_w=7.0, pad=16)
    accent_note_card(c, 629.5, note_y, nw, note_h, 15, "CÂU HỎI THƯỜNG GẶP (FAQ)",
                     content.A4_FAQ, title_size=15.5, text_size=13.2, line_h=1.45, accent_w=7.0, pad=16)

    # 4 ô tính năng ngang
    tile_y = note_y + note_h + 20
    tw_tile, th_tile, gap = 278.5, 76, 17.5
    tiles = [
        ("shield", ("lin", 135, [(0, "#ffb300"), (1, "#f4511e")]), "Không cọc chống trốn", "Áp dụng du học Hàn"),
        ("school", ("lin", 135, [(0, "#29b6f6"), (1, "#1565c0")]), "Đào tạo tại Nghệ An", "Hướng dẫn từ A–Z"),
        ("hand_coins", ("lin", 135, [(0, "#26a69a"), (1, "#00796b")]), "Vay vốn 70–99 triệu", "Hộ nghèo, cận nghèo, DTTS"),
        ("handshake", ("lin", 135, [(0, "#ab47bc"), (1, "#6a1b9a")]), "Tư vấn tận nhà", "Hợp đồng minh bạch"),
    ]
    for i, (ic, icf, ttl, sub) in enumerate(tiles):
        feature_tile(c, 37.5 + i * (tw_tile + gap), tile_y, tw_tile, th_tile, 14,
                     ic, icf, ttl, sub, 15.0, 12.6, vertical=False)

    # Sóng chân trang & liên hệ
    wave_footer(c, top=1572, body_top=1614)
    contact_block(c, 38, 1686, scale=0.64)
    slogan(c, 920, 1696, 30)


def render_a4_du_hoc(out_path: str, year2026: bool = False, scale: float = 2.0) -> None:
    c = Canvas(W, H, scale)
    title = "THÔNG BÁO TUYỂN SINH DU HỌC 2026" if year2026 else "THÔNG BÁO TUYỂN SINH DU HỌC"
    _a4_common_shell(
        c,
        "TÀI LIỆU 01  •  BẢN CHÍNH THỨC",
        title, 48 if not year2026 else 45,
        "Du học Hàn Quốc  •  Du học Đài Loan  •  Tư vấn trực tiếp tại Nghệ An",
    )

    y0, cw, ch, r = 313, 573.5, 514, 16
    lx, rx = 37.5, 629.5
    pad = 18
    iw = cw - pad * 2

    # ---- Thẻ 1: Du học Hàn Quốc (bỏ toàn bộ phí du học)
    glass_card(c, lx, y0, cw, ch, r)
    card_header(c, lx, y0, cw, 60, r, None, "1. DU HỌC HÀN QUỐC", banner=assets.load("banner_kr"),
                fill=HEADER_BLUE, title_size=29, pad=20, right_badge=("KỲ T3 & T9", YELLOW_PILL, NAVY))
    highlight_box(c, lx + pad, y0 + 76, iw, 66, 11, "award", "ƯU ĐIỂM NỔI BẬT",
                  "TỈ LỆ BAY ĐẾN 90%*", "Không cọc chống trốn",
                  "Đào tạo tiếng tại Nghệ An", 11.5, 29, 13.0, 11.5, big_max_w=275)
    kr_bullets = [
        (CHECK_BLUE, "**Chương trình bao gồm:** 6 tháng–1 năm học tại trường Hàn; khóa tiếng Hàn tại VN; hoàn thiện hồ sơ; đưa đón tại Hàn Quốc."),
        (CHECK_BLUE, "**Đối tượng tuyển sinh:** Tốt nghiệp THPT, CĐ, ĐH ≤ 3 năm (du học tiếng), ≤ 5 năm (chuyên ngành CĐ); HS đang học lớp 12 dự bị; học bạ THPT TB **≥ 6.5**."),
        (CHECK_BLUE, "**Quy trình học:** Học tiếng tại VN **03 – 04 tháng**; tại Hàn **02 – 03 năm** (1 năm 2 kỳ T3 & T9; TB 1 tuần 1–2 buổi, thời gian còn lại đi làm thêm trang trải & gửi gia đình)."),
        (GREEN, "**Ưu điểm:** Không yêu cầu cọc chống trốn; đào tạo tiếng tại Nghệ An đến khi xuất cảnh; tỉ lệ bay đến **90%** (có điều kiện)."),
    ]
    cy = y0 + 158
    for ic_col, txt in kr_bullets:
        hh = check_item(c, lx + pad, cy, iw, txt, 14.8, ic_col, line_h=1.46)
        cy += hh + 12

    # ---- Thẻ 2: Du học Đài Loan (bỏ toàn bộ phí du học)
    glass_card(c, rx, y0, cw, ch, r)
    card_header(c, rx, y0, cw, 60, r, None, "2. DU HỌC ĐÀI LOAN", banner=assets.load("banner_tw"),
                fill=HEADER_BLUE, title_size=29, pad=20, right_badge=("THỰC TẬP LƯƠNG", YELLOW_PILL, NAVY))
    highlight_box(c, rx + pad, y0 + 76, iw, 66, 11, "piggy", "THỰC TẬP HƯỞNG LƯƠNG",
                  content.TW_INTERN_MONTH, content.TW_INTERN_VND,
                  "Đào tạo & miễn KTX tại Nghệ An", 11.5, 29, 13.0, 11.5, big_max_w=275)
    tw_bullets = [
        (CHECK_BLUE, "**Điều kiện tuyển sinh:** Nam, nữ **18 – 26 tuổi**; tốt nghiệp THPT trở lên; học bạ **≥ 6.0**."),
        (CHECK_BLUE, "**Các chuyên ngành học:** CNTT, điện – điện tử, cơ khí kỹ thuật, bán dẫn vật liệu, kinh tế kinh doanh, du lịch – nhà hàng khách sạn, thiết kế, ngôn ngữ, sinh học, thực phẩm, xây dựng..."),
        (GREEN, "**Ưu điểm:** Đào tạo tại Nghệ An đến khi xuất cảnh; miễn phí KTX đến khi bay; được trường bố trí thực tập lương **23.800 TWD/tháng**; miễn học phí 6 tháng–1 năm (tùy trường) và miễn KTX 6 tháng–1 năm."),
    ]
    cy = y0 + 158
    for ic_col, txt in tw_bullets:
        hh = check_item(c, rx + pad, cy, iw, txt, 15.2, ic_col, line_h=1.52)
        cy += hh + 18

    _a4_bottom_section(c, y0 + ch + 18, compare_red_rows=(0, 1))
    c.img.convert("RGB").save(out_path, optimize=True)


def render_a4_xkld(out_path: str, year2026: bool = False, scale: float = 2.0) -> None:
    c = Canvas(W, H, scale)
    title = "THÔNG BÁO TUYỂN DỤNG XUẤT KHẨU LAO ĐỘNG 2026" if year2026 else "THÔNG BÁO TUYỂN DỤNG XUẤT KHẨU LAO ĐỘNG"
    _a4_common_shell(
        c,
        "TÀI LIỆU 02  •  BẢN CHÍNH THỨC",
        title, 42 if not year2026 else 40,
        "Xuất khẩu lao động Đài Loan  •  Thực tập sinh Nhật Bản  •  Hỗ trợ vay vốn 70–99 triệu VND",
    )

    y0, cw, ch, r = 313, 573.5, 514, 16
    lx, rx = 37.5, 629.5
    pad = 18
    iw = cw - pad * 2

    # ---- Thẻ 1: XKLĐ Đài Loan (30.500 TWD)
    glass_card(c, lx, y0, cw, ch, r)
    card_header(c, lx, y0, cw, 60, r, None, "1. XKLĐ ĐÀI LOAN", banner=assets.load("banner_tw"),
                fill=HEADER_RED, title_size=29, pad=20, right_badge=("BAY 1–2 THÁNG*", YELLOW_PILL, NAVY),
                banner_opacity=0.38)
    highlight_box(c, lx + pad, y0 + 76, iw, 66, 11, "money", "MỨC LƯƠNG / THÁNG",
                  content.TW_SALARY, content.TW_SALARY_VND, "(Chưa gồm tăng ca)",
                  11.5, 31, 13.0, 11.5, big_max_w=280)
    tw_bullets = [
        "**Điều kiện tuyển:** Nam, nữ **18 – 49 tuổi**, không yêu cầu bằng cấp.",
        "**Đơn hàng:** Chế biến thực phẩm (cơm hộp, bánh mì, mì hộp); nhà máy (sản xuất, kiểm tra, đóng gói); công xưởng (hàn, lắp ghép, chế tạo máy); nông nghiệp; xây dựng tay nghề...",
        "**Thời gian bay:** **1 – 2 tháng** (tính từ khi hồ sơ đầy đủ và đạt phỏng vấn).",
        "**Quyền lợi:** Thoải mái chọn đơn hàng & nơi làm; tư vấn tại nhà; HĐ 3 năm (gia hạn). Cấp hồ sơ vay vốn **70 – 99 triệu VND** (hộ nghèo, cận nghèo, DTTS); hỗ trợ sau bay **7 – 10 triệu VND**.",
    ]
    cy = y0 + 158
    for txt in tw_bullets:
        hh = check_item(c, lx + pad, cy, iw, txt, 14.8, CHECK_BLUE, line_h=1.46)
        cy += hh + 13

    # ---- Thẻ 2: Thực tập sinh Nhật Bản
    glass_card(c, rx, y0, cw, ch, r)
    card_header(c, rx, y0, cw, 60, r, None, "2. THỰC TẬP SINH NHẬT BẢN", banner=assets.load("banner_jp"),
                fill=HEADER_RED, title_size=29, pad=20, right_badge=("HĐ 3 NĂM+", YELLOW_PILL, NAVY),
                banner_opacity=0.65)
    highlight_box(c, rx + pad, y0 + 76, iw, 66, 11, "money", "MỨC LƯƠNG / THÁNG",
                  content.JP_SALARY, content.JP_SALARY_VND, "(Chưa gồm tăng ca)",
                  11.5, 31, 13.0, 11.5, big_max_w=280)
    jp_bullets = [
        "**Điều kiện tuyển:** Nam, nữ **18 – 45 tuổi**; không yêu cầu bằng cấp, kinh nghiệm. Phỏng vấn trực tiếp hoặc qua điện thoại, máy tính.",
        "**Đơn hàng:** Chế biến thực phẩm; nhà máy (sản xuất, kiểm tra, đóng gói); công xưởng (hàn, lắp ghép, chế tạo máy); nông nghiệp; xây dựng tổng hợp...",
        "**Quyền lợi & Hỗ trợ:** Miễn phí học tập & rèn luyện tại Nghệ An đến khi bay; bảo hiểm sau 3 năm **90 – 120 triệu VND**; cấp hồ sơ vay vốn **70 – 99 triệu VND**; hỗ trợ sau bay **7 – 15 triệu VND**; cơ hội gia hạn, chuyển visa dài hạn & bảo lãnh (nếu đủ điều kiện luật Nhật).",
    ]
    cy = y0 + 158
    for txt in jp_bullets:
        hh = check_item(c, rx + pad, cy, iw, txt, 15.0, CHECK_BLUE, line_h=1.50)
        cy += hh + 16

    _a4_bottom_section(c, y0 + ch + 18, compare_red_rows=(2, 3))
    c.img.convert("RGB").save(out_path, optimize=True)


def _mini_subcard_header(c: Canvas, x, y, w, title, badge_txt, badge_fill, badge_col):
    c.text(x, y + 18, title, "anton", 26, NAVY, anchor="lm")
    bs = 11.2
    bh = 23.0
    pad = 11.0
    bw = c.text_w(badge_txt, "extrabold", bs) + pad * 2
    pill(c, x + w - bw, y + 6, bh, badge_txt, bs, fill=badge_fill, color=badge_col,
         key="extrabold", icon_name=None, pad=pad, border=None, tracking=0.03, shadow=False)


def render_a4_tong_hop(out_path: str, scale: float = 2.0) -> None:
    """Bản tổng hợp 1 trang A4 gộp cả Du học & Xuất khẩu lao động."""
    c = Canvas(W, H, scale)
    sky_background(c, glow_center=(0.45, 0.35), glow_r=(0.82, 0.45), rays=True, seed=17)
    skyline(c, 0, W, 1595, 130, opacity=0.22, seed=29)

    # 1. Header trắng
    hx, hy, hw, hh, hr = 37.5, 22.0, 1165.5, 114.0, 17.0
    glass_card(c, hx, hy, hw, hh, hr, fill=(255, 255, 255, 246), border=WHITE, bw=1.5)
    brand_header(c, hx + 20, hy + 24, logo_h=66, name_size=25.0, addr_size=14.5, gap=16)
    _header_people(c, hx, hy, hw, hh, hr)

    # 2. Tiêu đề
    pill(c, W / 2, 148, 28, "TÀI LIỆU TỔNG HỢP  •  DU HỌC & XUẤT KHẨU LAO ĐỘNG", 12.8, center=True, tracking=0.04)
    headline(c, W / 2, 180, "TUYỂN SINH DU HỌC & XUẤT KHẨU LAO ĐỘNG", 42, max_w=1145)
    rule_subtitle(c, W / 2, 254,
                  "Du học Hàn Quốc  •  Du học Đài Loan  •  XKLĐ Đài Loan  •  Thực tập sinh Nhật Bản",
                  14.5, line_len=48, gap=12)

    # 3. CHƯƠNG TRÌNH 01: TUYỂN SINH DU HỌC
    p1_y, p1_h = 276, 366
    glass_card(c, 37.5, p1_y, 1165.5, p1_h, 16, fill=(240, 249, 255, 236))
    program_section_header(c, 37.5, p1_y, 1165.5, 58, 16, "cap",
                           "CHƯƠNG TRÌNH 01", "TUYỂN SINH DU HỌC", fill=HEADER_BLUE)

    sy1, sh1, sw = p1_y + 70, 284, 558
    lx, rx = 56, 626
    pad = 16
    iw = sw - pad * 2

    # 1.1 Du học Hàn Quốc
    glass_card(c, lx, sy1, sw, sh1, 13, fill=(255, 255, 255, 235), border="#d7eafa", bw=1.2, shadow=False)
    _mini_subcard_header(c, lx + pad, sy1 + 10, iw, "1. DU HỌC HÀN QUỐC", "KỲ T3 & T9",
                         ("lin", 180, [(0, "#1565c0"), (1, "#0d47a1")]), WHITE)
    highlight_box(c, lx + pad, sy1 + 48, iw, 54, 9, "award", "ƯU ĐIỂM NỔI BẬT",
                  "TỈ LỆ BAY ĐẾN 90%*", "Không cọc chống trốn", "Đào tạo tiếng tại Nghệ An",
                  10.5, 25, 11.8, 10.5, big_max_w=260)
    cy = sy1 + 114
    for col_ic, txt in [
        (GREEN, "**Không** cọc chống trốn; đào tạo tiếng tại Nghệ An đến khi xuất cảnh; tỉ lệ bay đến **90%** (đủ HS & PV)."),
        (CHECK_BLUE, "**Đối tượng:** Tốt nghiệp THPT/CĐ/ĐH ≤ 3 năm (tiếng), ≤ 5 năm (CĐ); HS lớp 12 dự bị; học bạ **≥ 6.5**."),
        (CHECK_BLUE, "**Lộ trình:** **3–4 tháng** tiếng tại VN; **2–3 năm** tại Hàn (2 kỳ T3 & T9; học 1–2 buổi/tuần, còn lại đi làm thêm)."),
    ]:
        cy += check_item(c, lx + pad, cy, iw, txt, 12.4, col_ic, line_h=1.38) + 8

    # 1.2 Du học Đài Loan
    glass_card(c, rx, sy1, sw, sh1, 13, fill=(255, 255, 255, 235), border="#d7eafa", bw=1.2, shadow=False)
    _mini_subcard_header(c, rx + pad, sy1 + 10, iw, "2. DU HỌC ĐÀI LOAN", "THỰC TẬP LƯƠNG",
                         ("lin", 180, [(0, "#1565c0"), (1, "#0d47a1")]), WHITE)
    highlight_box(c, rx + pad, sy1 + 48, iw, 54, 9, "piggy", "THỰC TẬP HƯỞNG LƯƠNG",
                  content.TW_INTERN_MONTH, content.TW_INTERN_VND, "Đào tạo & miễn KTX tại Nghệ An",
                  10.5, 25, 11.8, 10.5, big_max_w=260)
    cy = sy1 + 114
    for col_ic, txt in [
        (GREEN, "**Điều kiện:** Nam, nữ **18 – 26 tuổi**; tốt nghiệp THPT trở lên; học bạ **≥ 6.0**."),
        (GREEN, "**Ưu đãi:** Miễn học phí & KTX 6 tháng–1 năm (tùy trường); đào tạo & miễn KTX tại Nghệ An đến khi bay."),
    ]:
        cy += check_item(c, rx + pad, cy, iw, txt, 12.4, col_ic, line_h=1.38) + 7
    section_label(c, rx + pad, cy + 7, iw, "CHUYÊN NGÀNH ĐÀO TẠO", 11.0, line=False)
    chips(c, rx + pad, cy + 20, iw, content.TW_MAJORS_STANDEE, 11.2, h=22, gap=6, row_gap=6)

    # 4. CHƯƠNG TRÌNH 02: XUẤT KHẨU LAO ĐỘNG
    p2_y, p2_h = 656, 422
    glass_card(c, 37.5, p2_y, 1165.5, p2_h, 16, fill=(240, 249, 255, 236))
    program_section_header(c, 37.5, p2_y, 1165.5, 58, 16, "briefcase",
                           "CHƯƠNG TRÌNH 02", "XUẤT KHẨU LAO ĐỘNG", fill=HEADER_STANDEE_RED)

    sy2, sh2 = p2_y + 70, 256
    # 2.1 XKLĐ Đài Loan (30.500 TWD)
    glass_card(c, lx, sy2, sw, sh2, 13, fill=(255, 255, 255, 235), border="#d7eafa", bw=1.2, shadow=False)
    _mini_subcard_header(c, lx + pad, sy2 + 10, iw, "1. XKLĐ ĐÀI LOAN", "BAY 1–2 THÁNG*", RED_PILL, WHITE)
    highlight_box(c, lx + pad, sy2 + 48, iw, 54, 9, "money", "MỨC LƯƠNG / THÁNG",
                  content.TW_SALARY, content.TW_SALARY_VND, "(Chưa gồm tăng ca)",
                  10.5, 27, 12.0, 10.5, big_max_w=260)
    cy = sy2 + 114
    for txt in [
        "**Điều kiện:** Nam, nữ **18 – 49 tuổi**; không yêu cầu bằng cấp.",
        "**Thời gian bay:** **1 – 2 tháng** (đủ hồ sơ & đạt PV); HĐ 3 năm (gia hạn lâu dài).",
        "**Quyền lợi:** Chọn đơn hàng & nơi làm; tư vấn tại nhà; cấp hồ sơ hỗ trợ sau bay **7 – 10 triệu VND**.",
    ]:
        cy += check_item(c, lx + pad, cy, iw, txt, 12.4, GREEN, line_h=1.38) + 8

    # 2.2 Thực tập sinh Nhật Bản
    glass_card(c, rx, sy2, sw, sh2, 13, fill=(255, 255, 255, 235), border="#d7eafa", bw=1.2, shadow=False)
    _mini_subcard_header(c, rx + pad, sy2 + 10, iw, "2. THỰC TẬP SINH NHẬT BẢN", "HĐ 3 NĂM+", RED_PILL, WHITE)
    highlight_box(c, rx + pad, sy2 + 48, iw, 54, 9, "money", "MỨC LƯƠNG / THÁNG",
                  content.JP_SALARY, content.JP_SALARY_VND, "(Chưa gồm tăng ca)",
                  10.5, 27, 12.0, 10.5, big_max_w=260)
    cy = sy2 + 114
    for txt in [
        "**Điều kiện:** Nam, nữ **18 – 45 tuổi**; không cần bằng cấp, KN; PV trực tiếp hoặc online.",
        "**Quyền lợi:** Miễn phí học tập tại Nghệ An; BH sau 3 năm **90 – 120 triệu VND**; hỗ trợ sau bay **7 – 15 triệu VND**.",
        "**Lâu dài:** Cơ hội gia hạn, chuyển visa dài hạn & bảo lãnh (nếu đủ điều kiện luật Nhật).",
    ]:
        cy += check_item(c, rx + pad, cy, iw, txt, 12.4, GREEN, line_h=1.38) + 7

    # Đơn hàng đa dạng + thanh vay vốn
    dh_y = sy2 + sh2 + 12
    lbl_w = c.text(56, dh_y + 12, "ĐƠN HÀNG ĐA DẠNG:", "extrabold", 12.2, NAVY, anchor="lm")
    chips(c, 56 + lbl_w + 10, dh_y, 1148 - lbl_w - 28, content.XKLD_ORDERS_STANDEE, 11.4, h=24, gap=7)

    loan_y = dh_y + 34
    c.rrect(56, loan_y, 1128, 38, 10, fill=("lin", 90, [(0, "#0d47a1"), (1, "#1976d2")]))
    icon(c, "hand_coins", 82, loan_y + 19, 22, "#ffd54a", stroke=1.9)
    c.rich(104, loan_y + 9, 1060,
           "Cấp hồ sơ vay vốn **70 – 99 triệu VND** cho hộ nghèo, cận nghèo, dân tộc thiểu số",
           14.5, WHITE, line_h=1.3, colors={"bold": "#ffd54a"})

    # 5. BẢNG SO SÁNH NHANH 4 CHƯƠNG TRÌNH
    tbl_y = p2_y + p2_h + 16
    tbl_h = comparison_table_card(
        c, 37.5, tbl_y, 1165.5, 16,
        "BẢNG SO SÁNH NHANH 4 CHƯƠNG TRÌNH TẠI PEX VIỆT NAM",
        content.COMPARE_HEADER, content.COMPARE_ROWS, content.COMPARE_COL_RATIOS,
        size=13.5, head_h=38, row_h=52, red_first_rows=(0, 1, 2, 3), pad=16, title_size=17.0,
    )

    # 6. 4 ô điểm mạnh ngang
    tile_y = tbl_y + tbl_h + 18
    tw_tile, th_tile, gap = 278.5, 70, 17.5
    tiles = [
        ("shield", ("lin", 135, [(0, "#ffb300"), (1, "#f4511e")]), "Không cọc chống trốn", "Áp dụng du học Hàn"),
        ("school", ("lin", 135, [(0, "#29b6f6"), (1, "#1565c0")]), "Đào tạo tại Nghệ An", "Miễn KTX đến bay (ĐL)"),
        ("hand_coins", ("lin", 135, [(0, "#26a69a"), (1, "#00796b")]), "Vay vốn 70–99 triệu", "Hộ nghèo, cận nghèo, DTTS"),
        ("handshake", ("lin", 135, [(0, "#ab47bc"), (1, "#6a1b9a")]), "Tư vấn tận nhà", "Hợp đồng minh bạch"),
    ]
    for i, (ic, icf, ttl, sub) in enumerate(tiles):
        feature_tile(c, 37.5 + i * (tw_tile + gap), tile_y, tw_tile, th_tile, 14,
                     ic, icf, ttl, sub, 14.5, 12.2, vertical=False)

    # 7. Ghi chú nhỏ + sóng chân trang
    c.text(W / 2, tile_y + th_tile + 24, content.FOOTNOTE_STANDEE, "semibolditalic", 11.2,
           "#0d47a1", anchor="mm", max_w=1160)
    wave_footer(c, top=1572, body_top=1614)
    contact_block(c, 38, 1686, scale=0.64)
    slogan(c, 920, 1696, 30)
    c.img.convert("RGB").save(out_path, optimize=True)
