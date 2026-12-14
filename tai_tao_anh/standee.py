"""Sinh ảnh Standee khổ đứng 60×160cm (3543×9449 px @ 150 DPI).

  * 04_STANDEE_60x160cm_150dpi.png
"""
from __future__ import annotations

from . import assets, content
from .canvas import Canvas
from .components import (
    BLUE_LABEL, CHECK_BLUE, GREEN, HEADER_BLUE, HEADER_STANDEE_RED, NAVY, RED,
    RED_PILL, WHITE,
    brand_header, check_item, chips, comparison_table_card, feature_tile,
    glass_card, headline, highlight_box, pill, program_section_header,
    rule_subtitle, section_label, sky_background, skyline, slogan, wave_footer,
)
from .icons import icon

# Hệ toạ độ thiết kế 1/2 kích thước thật (3543×9449 ở scale=2.0)
W, H = 1771.5, 4724.5


def _subcard_header(c: Canvas, x, y, w, title, badge_txt, badge_fill, badge_col):
    c.text(x, y + 32, title, "anton", 44, NAVY, anchor="lm")
    bs = 18.5
    bh = 38.0
    pad = 18.0
    bw = c.text_w(badge_txt, "extrabold", bs) + pad * 2
    pill(c, x + w - bw, y + 12, bh, badge_txt, bs, fill=badge_fill, color=badge_col,
         key="extrabold", icon_name=None, pad=pad, border=None, tracking=0.03, shadow=False)


def render_standee(out_path: str, scale: float = 2.0) -> None:
    c = Canvas(W, H, scale)
    sky_background(c, glow_center=(0.45, 0.22), glow_r=(0.85, 0.35), rays=True, seed=9)
    skyline(c, 0, W, 4210, 320, opacity=0.22, seed=19)

    # 1. Header trắng bo góc trên cùng
    glass_card(c, 68, 54, 1635, 224, 34, fill=(255, 255, 255, 246), border=WHITE, bw=2.0)
    brand_header(c, 114, 100, logo_h=132, name_size=45, addr_size=27, gap=34)

    # 2. Hero: quả địa cầu bên phải + tiêu đề 3D bên trái
    globe = assets.load("globe")
    if globe is not None:
        c.image(globe, 1185, 262, w=586)

    cx = 602
    pill(c, cx, 304, 60, "THÔNG BÁO CHÍNH THỨC  •  PEX VIỆT NAM", 23.5, center=True, tracking=0.04)
    headline(c, cx, 378, "TUYỂN SINH DU HỌC &", 114, max_w=1110)
    headline(c, cx, 504, "XUẤT KHẨU LAO ĐỘNG", 114, max_w=1110)
    rule_subtitle(c, cx, 698, "Hàn Quốc  •  Đài Loan  •  Nhật Bản", 32, line_len=115, gap=24)

    # 3. CHƯƠNG TRÌNH 01: TUYỂN SINH DU HỌC
    p1_y, p1_h = 874, 782
    glass_card(c, 68, p1_y, 1635, p1_h, 28, fill=(240, 249, 255, 236))
    program_section_header(c, 68, p1_y, 1635, 166, 28, "cap", "CHƯƠNG TRÌNH 01", "TUYỂN SINH DU HỌC",
                           fill=HEADER_BLUE)

    sy, sh = p1_y + 190, 564
    sw_card = 776
    lx, rx = 96, 899

    # 1.1 Du học Hàn Quốc (đã bỏ toàn bộ phí du học)
    glass_card(c, lx, sy, sw_card, sh, 20, fill=(255, 255, 255, 230), border="#d7eafa", bw=1.5, shadow=False)
    ip = lx + 28
    iw = sw_card - 56
    _subcard_header(c, ip, sy + 20, iw, "1. DU HỌC HÀN QUỐC", "KỲ T3 & T9",
                    ("lin", 180, [(0, "#1565c0"), (1, "#0d47a1")]), WHITE)
    highlight_box(c, ip, sy + 86, iw, 110, 14, "award", "ƯU ĐIỂM NỔI BẬT",
                  "TỈ LỆ BAY ĐẾN 90%*", "Không cọc chống trốn",
                  "Đào tạo tiếng tại Nghệ An đến bay", 16.5, 44, 19.5, 16.5, big_max_w=385)
    cy = sy + 216
    kr_items = [
        (GREEN, "**Không** yêu cầu cọc chống trốn; đào tạo tiếng tại Nghệ An đến khi xuất cảnh."),
        (GREEN, "**Tỉ lệ bay đến 90%** (áp dụng khi đủ hồ sơ & đạt phỏng vấn; hỗ trợ nộp lại kỳ tiếp theo)."),
        (CHECK_BLUE, "**Đối tượng:** Tốt nghiệp THPT/CĐ/ĐH ≤ 3 năm (tiếng), ≤ 5 năm (CĐ); HS lớp 12 dự bị; học bạ **≥ 6.5**."),
        (CHECK_BLUE, "**Lộ trình:** 3–4 tháng tiếng tại VN; 2–3 năm tại Hàn (1–2 buổi/tuần, còn lại đi làm thêm)."),
    ]
    for col_ic, txt in kr_items:
        hh = check_item(c, ip, cy, iw, txt, 20.0, col_ic, line_h=1.38)
        cy += hh + 12

    # 1.2 Du học Đài Loan (đã bỏ toàn bộ phí du học)
    glass_card(c, rx, sy, sw_card, sh, 20, fill=(255, 255, 255, 230), border="#d7eafa", bw=1.5, shadow=False)
    ip2 = rx + 28
    _subcard_header(c, ip2, sy + 20, iw, "2. DU HỌC ĐÀI LOAN", "THỰC TẬP LƯƠNG",
                    ("lin", 180, [(0, "#1565c0"), (1, "#0d47a1")]), WHITE)
    highlight_box(c, ip2, sy + 86, iw, 110, 14, "piggy", "THỰC TẬP HƯỞNG LƯƠNG",
                  content.TW_INTERN_MONTH, content.TW_INTERN_VND,
                  "Đào tạo & miễn KTX tại Nghệ An", 16.5, 44, 19.5, 16.5, big_max_w=385)
    cy = sy + 216
    tw_items = [
        (GREEN, "**Điều kiện:** Nam, nữ **18 – 26 tuổi**; tốt nghiệp THPT+; học bạ **≥ 6.0**."),
        (GREEN, "**Ưu đãi:** Miễn học phí & KTX 6 tháng–1 năm (tùy trường); đào tạo & miễn KTX Nghệ An đến khi bay."),
    ]
    for col_ic, txt in tw_items:
        hh = check_item(c, ip2, cy, iw, txt, 20.0, col_ic, line_h=1.38)
        cy += hh + 14
    section_label(c, ip2, cy + 14, iw, "CHUYÊN NGÀNH ĐÀO TẠO", 18.0, line=False)
    chips(c, ip2, cy + 38, iw, content.TW_MAJORS_STANDEE, 18.0, h=38, gap=10, row_gap=10)

    # 4. CHƯƠNG TRÌNH 02: XUẤT KHẨU LAO ĐỘNG
    p2_y, p2_h = 1716, 900
    glass_card(c, 68, p2_y, 1635, p2_h, 28, fill=(240, 249, 255, 236))
    program_section_header(c, 68, p2_y, 1635, 166, 28, "briefcase", "CHƯƠNG TRÌNH 02", "XUẤT KHẨU LAO ĐỘNG",
                           fill=HEADER_STANDEE_RED)

    sy2, sh2 = p2_y + 194, 514
    # 2.1 XKLĐ Đài Loan (30.500 TWD)
    glass_card(c, lx, sy2, sw_card, sh2, 20, fill=(255, 255, 255, 230), border="#d7eafa", bw=1.5, shadow=False)
    _subcard_header(c, ip, sy2 + 20, iw, "1. XKLĐ ĐÀI LOAN", "BAY 1–2 THÁNG*", RED_PILL, WHITE)
    highlight_box(c, ip, sy2 + 86, iw, 110, 14, "money", "MỨC LƯƠNG / THÁNG",
                  content.TW_SALARY, content.TW_SALARY_VND, "Chưa gồm tăng ca",
                  16.5, 48, 20.0, 16.5, big_max_w=390)
    cy = sy2 + 216
    for txt in [
        "**Điều kiện:** Nam, nữ **18 – 49 tuổi**; không yêu cầu bằng cấp.",
        "**Thời gian bay:** **1 – 2 tháng** (tính từ khi đủ hồ sơ & đạt phỏng vấn); HĐ 3 năm (gia hạn lâu dài).",
        "**Quyền lợi:** Chọn đơn hàng & địa điểm; tư vấn tại nhà; cấp hồ sơ sau bay **7 – 10 triệu VND**.",
    ]:
        hh = check_item(c, ip, cy, iw, txt, 20.0, GREEN, line_h=1.38)
        cy += hh + 14

    # 2.2 Thực tập sinh Nhật Bản
    glass_card(c, rx, sy2, sw_card, sh2, 20, fill=(255, 255, 255, 230), border="#d7eafa", bw=1.5, shadow=False)
    _subcard_header(c, ip2, sy2 + 20, iw, "2. THỰC TẬP SINH NHẬT BẢN", "HĐ 3 NĂM+", RED_PILL, WHITE)
    highlight_box(c, ip2, sy2 + 86, iw, 110, 14, "money", "MỨC LƯƠNG / THÁNG",
                  content.JP_SALARY, content.JP_SALARY_VND, "Chưa gồm tăng ca",
                  16.5, 48, 20.0, 16.5, big_max_w=390)
    cy = sy2 + 216
    for txt in [
        "**Điều kiện:** Nam, nữ **18 – 45 tuổi**; không cần bằng cấp, KN; PV trực tiếp hoặc online.",
        "**Quyền lợi:** Miễn phí học tập tại Nghệ An đến khi bay; bảo hiểm sau 3 năm **90 – 120 triệu VND**; cấp hồ sơ sau bay **7 – 15 triệu VND**.",
        "**Lâu dài:** Cơ hội gia hạn, chuyển visa dài hạn & bảo lãnh (nếu đủ điều kiện luật Nhật).",
    ]:
        hh = check_item(c, ip2, cy, iw, txt, 20.0, GREEN, line_h=1.38)
        cy += hh + 12

    # Dải đơn hàng đa dạng + thanh vay vốn
    dh_y = sy2 + sh2 + 30
    lw_lbl = c.text(96, dh_y + 18, "ĐƠN HÀNG ĐA DẠNG:", "extrabold", 19.5, NAVY, anchor="lm")
    chips(c, 96 + lw_lbl + 16, dh_y, 1635 - lw_lbl - 72, content.XKLD_ORDERS_STANDEE, 18.0, h=38, gap=10)

    loan_y = dh_y + 62
    c.rrect(96, loan_y, 1579, 74, 18, fill=("lin", 90, [(0, "#0d47a1"), (1, "#1976d2")]))
    icon(c, "hand_coins", 142, loan_y + 37, 36, "#ffd54a", stroke=1.9)
    c.rich(178, loan_y + 19, 1470,
           "Cấp hồ sơ vay vốn **70 – 99 triệu VND** cho hộ nghèo, cận nghèo, dân tộc thiểu số",
           24.5, WHITE, line_h=1.3, colors={"bold": "#ffd54a"})

    # 5. BẢNG SO SÁNH NHANH 4 CHƯƠNG TRÌNH (bỏ cột Chi phí)
    tbl_y = p2_y + p2_h + 44
    tbl_h = comparison_table_card(
        c, 68, tbl_y, 1635, 28,
        "BẢNG SO SÁNH NHANH 4 CHƯƠNG TRÌNH TẠI PEX VIỆT NAM",
        content.COMPARE_HEADER, content.COMPARE_ROWS, content.COMPARE_COL_RATIOS,
        size=21.0, head_h=62, row_h=82, red_first_rows=(0, 1, 2, 3), pad=30,
    )

    # 6. Lưới 2×2 điểm mạnh + ghi chú + nhóm 5 người
    grid_y = tbl_y + tbl_h + 50
    tw_tile, th_tile, tgap = 368, 256, 22
    tiles = [
        ("shield", ("lin", 135, [(0, "#ffb300"), (1, "#f4511e")]), "KHÔNG CỌC CHỐNG TRỐN", "Áp dụng du học Hàn Quốc"),
        ("school", ("lin", 135, [(0, "#29b6f6"), (1, "#1565c0")]), "ĐÀO TẠO TẠI NGHỆ AN", "Miễn KTX đến bay (Đài Loan)"),
        ("doc", ("lin", 135, [(0, "#26a69a"), (1, "#00796b")]), "HỢP ĐỒNG MINH BẠCH", "Xử lý rõ ràng nếu trượt visa"),
        ("handshake", ("lin", 135, [(0, "#ab47bc"), (1, "#6a1b9a")]), "TƯ VẤN TẬN NHÀ", "Theo nguyện vọng từng gia đình"),
    ]
    for idx, (ic, icf, ttl, sub) in enumerate(tiles):
        col_i, row_i = idx % 2, idx // 2
        feature_tile(c, 68 + col_i * (tw_tile + tgap), grid_y + row_i * (th_tile + tgap),
                     tw_tile, th_tile, 26, ic, icf, ttl, sub, 22.0, 18.0, vertical=True)

    note_y = grid_y + 2 * th_tile + tgap + 32
    note_w = tw_tile * 2 + tgap
    glass_card(c, 68, note_y, note_w, 158, 22, fill=(255, 255, 255, 232), border=WHITE, bw=1.5)
    c.rich(94, note_y + 24, note_w - 52, content.FOOTNOTE_STANDEE, 18.5, NAVY, line_h=1.42,
           regular="semibolditalic", bold="bolditalic")

    # Nhóm 5 người phía dưới bên phải (nền sau sóng)
    people = assets.load("people")
    if people is not None:
        c.image(people, 756, 3592, w=1016)

    # 7. Sóng chân trang & thông tin liên hệ căn giữa
    wave_footer(c, top=4140, body_top=4208)
    icon(c, "sparkle", W / 2 - 365, 4296, 30, "#ffd54a")
    c.text(W / 2, 4296, content.CONTACT_LABEL, "bold", 27, "#dbeeff", anchor="mm", tracking=0.07)
    icon(c, "sparkle", W / 2 + 365, 4296, 30, "#ffd54a")

    # Khối số điện thoại căn giữa
    pr = 52
    name_w = c.text_w(content.CONTACT_NAME, "bold", 54)
    phone_w = c.text_w(content.PHONE, "anton", 120)
    tot_w = pr * 2 + 24 + name_w + 18 + phone_w
    sx = (W - tot_w) / 2
    pcy = 4424
    c.circle(sx + pr, pcy, pr + 7, fill=(255, 255, 255, 65))
    c.circle(sx + pr, pcy, pr, fill=("lin", 160, [(0, "#ffe27a"), (1, "#f5b301")]),
             outline=(80, 110, 160, 255), width=4)
    icon(c, "phone", sx + pr, pcy, pr * 1.05, NAVY, stroke=2.1)
    c.text(sx + pr * 2 + 24, pcy + 14, content.CONTACT_NAME, "bold", 54, WHITE)
    c.text(sx + pr * 2 + 24 + name_w + 18, pcy + 40, content.PHONE, "anton", 120,
           ("lin", 180, [(0, "#ffe680"), (1, "#ffc21a")]))

    slogan(c, W / 2, 4552, 66)
    c.text(W / 2, 4634, f"{content.COMPANY}  •  {content.ADDRESS}", "semibold", 22, "#cfe4ff", anchor="mm")
    c.img.convert("RGB").save(out_path, optimize=True)
