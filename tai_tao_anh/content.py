"""Nội dung chữ dùng chung cho mọi ấn phẩm (sửa ở đây để cập nhật toàn bộ).

Đã áp dụng yêu cầu cập nhật:
  * BỎ toàn bộ thông tin phí du học (Hàn Quốc 6.500–8.900 USD, Đài Loan
    50 triệu VND, "Tổng phí đến khi bay", cột "Chi phí" trong bảng...).
  * Lương XKLĐ Đài Loan: 30.500 TWD/tháng (≈ 23,8 triệu VND/tháng*).
"""

COMPANY = "CÔNG TY CỔ PHẦN ĐẦU TƯ PEX VIỆT NAM"
ADDRESS = "Số 11 D1, Phường Vinh Phú, Đại lộ Lê Nin, Nghệ An"
CONTACT_LABEL = "MỌI CHI TIẾT LIÊN HỆ TƯ VẤN & NỘP HỒ SƠ"
CONTACT_NAME = "A. Huy:"
PHONE = "096 379 4469"
SLOGAN = "Kết nối lao động — Kiến tạo tương lai"

# XKLĐ Đài Loan (tỉ giá tham khảo ≈ 780 VND/TWD như bản gốc)
TW_SALARY = "30.500 TWD"
TW_SALARY_VND = "≈ 23,8 triệu VND*"
TW_SALARY_VND_MONTH = "≈ 23,8 triệu VND/tháng*"
TW_SALARY_VND_SHORT = "≈23,8 tr"

# Nhật Bản
JP_SALARY = "18 - 22 MAN JPY"
JP_SALARY_VND = "≈ 28 – 38 triệu VND*"
JP_SALARY_VND_MONTH = "≈ 28 – 38 triệu VND/tháng*"

# Du học Đài Loan – thực tập hưởng lương (thu nhập, không phải phí)
TW_INTERN = "23.800 TWD"
TW_INTERN_MONTH = "23.800 TWD / THÁNG"
TW_INTERN_VND = "≈ 18 – 18,5 triệu VND*"

FOOTNOTE_SLIDE1 = (
    "* Quy đổi VND mang tính tham khảo, tùy theo tỷ giá hiện hành; "
    "mức lương chưa bao gồm tăng ca. Cam kết & điều kiện áp dụng theo hợp đồng."
)
FOOTNOTE_SLIDE2 = (
    "* Quy đổi VND mang tính tham khảo, tùy theo tỷ giá hiện hành. "
    "Chính sách hỗ trợ khi trượt visa áp dụng theo hợp đồng."
)
FOOTNOTE_SLIDE3 = "* Quy đổi VND mang tính tham khảo, tùy theo tỷ giá hiện hành; mức lương chưa bao gồm tăng ca."
FOOTNOTE_STANDEE = (
    "* Quy đổi VND mang tính tham khảo, tùy theo tỷ giá hiện hành; "
    "mức lương chưa bao gồm tăng ca. Các điều khoản và thời gian chờ cụ thể được ghi rõ trong hợp đồng."
)

# Chuyên ngành đào tạo (Du học Đài Loan)
TW_MAJORS_LED = [
    "Công nghệ thông tin", "Điện – Điện tử", "Cơ khí kỹ thuật", "Bán dẫn – Vật liệu",
    "Kinh tế – Kinh doanh", "Du lịch – Nhà hàng khách sạn", "Thiết kế", "Ngôn ngữ",
    "Sinh học", "Thực phẩm", "Xây dựng...",
]
TW_MAJORS_STANDEE = [
    "CNTT", "Điện – Điện tử", "Cơ khí kỹ thuật", "Bán dẫn vật liệu",
    "Kinh tế – KD", "DL – NHKS", "Thiết kế", "Ngôn ngữ",
    "Sinh học", "Thực phẩm", "Xây dựng...",
]

# Đơn hàng XKLĐ
TW_ORDERS_LED = [
    "Chế biến thực phẩm (cơm hộp, bánh mì, mì hộp)",
    "Nhà máy: sản xuất, kiểm tra, đóng gói",
    "Công xưởng: hàn, lắp ghép, chế tạo máy",
    "Nông nghiệp (trồng, thu hoạch, đóng gói)",
    "Xây dựng tay nghề...",
]
JP_ORDERS_LED = [
    "Thực phẩm", "Nhà máy sản xuất, đóng gói", "Công xưởng: hàn, chế tạo máy",
    "Nông nghiệp", "Xây dựng tổng hợp",
]
XKLD_ORDERS_STANDEE = [
    "Chế biến thực phẩm", "Nhà máy sản xuất, đóng gói",
    "Công xưởng: hàn, chế tạo máy", "Nông nghiệp", "Xây dựng...",
]

# Bảng so sánh 4 chương trình (bỏ cột Chi phí theo yêu cầu)
COMPARE_HEADER = ["Chương trình", "Độ tuổi", "Bằng cấp / ĐK", "Thu nhập dự kiến", "Thời gian bay"]
COMPARE_COL_RATIOS = [0.16, 0.16, 0.22, 0.26, 0.20]
COMPARE_ROWS = [
    ["Du học Hàn Quốc", "Theo hồ sơ (≤3–5 năm)", "THPT+ (học bạ ≥ 6.5)", "Làm thêm hợp pháp", "Sau 3–4T tiếng (T3, T9)"],
    ["Du học Đài Loan", "18 – 26 tuổi", "THPT+ (học bạ ≥ 6.0)", "Thực tập 23.800 TWD (≈18 tr)", "Theo kỳ nhập học"],
    ["XKLĐ Đài Loan", "18 – 49 tuổi", "Không yêu cầu", f"{TW_SALARY} ({TW_SALARY_VND_SHORT})*", "1 – 2 tháng (đủ HS & PV)"],
    ["TTS Nhật Bản", "18 – 45 tuổi", "Không yêu cầu", "18–22 Man JPY (≈28–38 tr)*", "Theo lịch đào tạo & PV"],
]

# Hộp Cam kết & FAQ trên A4 (không đề cập phí du học)
A4_COMMITMENTS = [
    "**“Tỉ lệ bay đến 90%” (Du học Hàn):** áp dụng khi đủ hồ sơ, đạt điều kiện trường & phỏng vấn; quyền lợi được quy định rõ theo hợp đồng.",
    "**“Bay 1 – 2 tháng” (XKLĐ Đài Loan):** tính từ khi hồ sơ đầy đủ và đạt phỏng vấn.",
    "**Ngoại tệ & quy đổi:** ghi ngoại tệ trước, VND là quy đổi tham khảo tùy theo tỷ giá hiện hành.",
]
A4_FAQ = [
    "**Trượt visa thì sao?** Hỗ trợ nộp lại kỳ tiếp theo hoặc giải quyết theo hợp đồng đã ký (trong 15 ngày làm việc).",
    "**Có phải cọc không?** Du học Hàn Quốc không cọc chống trốn; mọi thủ tục thực hiện minh bạch theo hợp đồng, có biên nhận.",
    "**Chờ tối đa bao lâu?** XKLĐ Đài Loan 1–2 tháng; Du học Hàn 3–4 tháng tiếng; các diện khác báo rõ trước khi ký HĐ.",
]
