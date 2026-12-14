"""Trích xuất tài nguyên ảnh chụp (raster) từ file gốc.

Những phần là *ảnh chụp thật* (quả địa cầu + máy bay, nhóm người, ảnh phố/cung điện
trên banner thẻ) không thể sinh bằng code vector, nên được cắt một lần từ ảnh gốc
và lưu vào ``assets/`` (PNG RGBA trong suốt). Logo lấy trực tiếp từ ảnh RGBA
nhúng trong DOCX. Mọi thứ khác (nền, chữ, thẻ, icon, bảng, sóng...) đều được
vẽ lại hoàn toàn bằng code.
"""
from __future__ import annotations

from collections import deque
import io
import math
import os
import zipfile

from PIL import Image, ImageDraw, ImageFilter

from .canvas import fade_mask

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

SLIDE1 = "01_LED_slide1_tong_quan_1920x1080.png"
SLIDE2 = "02_LED_slide2_du_hoc_1920x1080.png"
SLIDE3 = "03_LED_slide3_xkld_1920x1080.png"
STANDEE = "04_STANDEE_60x160cm_150dpi.png"

# Banner thành phố (lấy từ Slide 2 và Slide 3 vì góc phải không bị pill che chữ)
BANNER_SPECS: dict[str, tuple[str, tuple[int, int, int, int], float]] = {
    "banner_kr": (SLIDE2, (1150, 516, 1886, 708), 0.38),
    "banner_tw": (SLIDE2, (3000, 516, 3728, 708), 0.38),
    "banner_jp": (SLIDE3, (2930, 516, 3728, 708), 0.38),
}


def _extract_logo(src_dir: str, out_path: str) -> bool:
    for fn in sorted(os.listdir(src_dir)):
        if not fn.lower().endswith(".docx"):
            continue
        try:
            with zipfile.ZipFile(os.path.join(src_dir, fn)) as z:
                for n in z.namelist():
                    if not n.startswith("word/media/"):
                        continue
                    im = Image.open(io.BytesIO(z.read(n)))
                    if im.mode == "RGBA" and abs(im.width / im.height - 912 / 378) < 0.05:
                        im.save(out_path, optimize=True)
                        return True
        except zipfile.BadZipFile:
            continue
    return False


def _fit_circle(px, cx0: float, cy0: float, r_hi: int, r_lo: int, angles) -> tuple[float, float, float]:
    pts = []
    for ang in angles:
        rad = math.radians(ang)
        for r in range(r_hi, r_lo, -1):
            x, y = int(cx0 + r * math.cos(rad)), int(cy0 + r * math.sin(rad))
            p = px[x, y]
            if sum(p) < 520 or (p[0] > 140 and p[2] < 170):
                pts.append((x, y))
                break
    best = (sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts), (r_hi + r_lo) / 2)

    def err(cx, cy, r):
        return sum((math.hypot(x - cx, y - cy) - r) ** 2 for x, y in pts)

    for step in (8, 4, 2, 1, 0.5, 0.25):
        for dx in (-step, 0, step):
            for dy in (-step, 0, step):
                nx, ny = best[0] + dx, best[1] + dy
                nr = sum(math.hypot(x - nx, y - ny) for x, y in pts) / len(pts)
                if err(nx, ny, nr) < err(*best):
                    best = (nx, ny, nr)
    return best


def _extract_globe_from_standee(st_path: str, out_path: str) -> None:
    """Cắt quả địa cầu + máy bay trong suốt từ Standee (không bị người che đáy)."""
    with Image.open(st_path) as im:
        st = im.convert("RGB")
    px = st.load()
    angles = [a for a in range(0, 360, 5) if not (158 <= a <= 202 or a >= 332 or a <= 26)]
    cx, cy, R = _fit_circle(px, 2955, 1100, 585, 520, angles)

    x0 = max(0, int(cx - R - 4))
    y0 = max(0, int(cy - R - 4))
    x1 = min(st.width, int(cx + R + 12))
    y1 = min(st.height, int(cy + R + 4))
    crop = st.crop((x0, y0, x1, y1)).convert("RGBA")
    cw, ch = crop.size
    rcx, rcy = cx - x0, cy - y0

    m = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(m).ellipse((rcx - R, rcy - R, rcx + R, rcy + R), fill=255)
    # Giữ phần cánh máy bay nhô nhẹ ra ngoài mép phải vòng tròn
    cpx = crop.load()
    mpx = m.load()
    rx_min = int(cw * 0.72)
    q = deque()
    vis = set()
    for y in range(ch):
        q.append((cw - 1, y))
    for x in range(rx_min, cw):
        q.append((x, 0))
        q.append((x, ch - 1))
    sky_r = set()
    while q:
        ux, uy = q.popleft()
        if (ux, uy) in vis:
            continue
        vis.add((ux, uy))
        r_, g_, b_ = cpx[ux, uy][:3]
        if math.hypot(ux - rcx, uy - rcy) > R - 1.5 and b_ - r_ > 25 and r_ < 200:
            sky_r.add((ux, uy))
            for nx, ny in ((ux + 1, uy), (ux - 1, uy), (ux, uy + 1), (ux, uy - 1)):
                if rx_min <= nx < cw and 0 <= ny < ch and (nx, ny) not in vis:
                    q.append((nx, ny))
    for y in range(int(ch * 0.25), int(ch * 0.65)):
        for x in range(int(cw * 0.8), cw):
            if (x, y) not in sky_r and cpx[x, y][0] > 140:
                mpx[x, y] = 255

    m = m.filter(ImageFilter.GaussianBlur(0.9))
    crop.putalpha(m)
    crop.save(out_path, optimize=True)


def _extract_people_from_standee(st_path: str, out_path: str) -> None:
    """Cắt nhóm 5 người với nền hoàn toàn trong suốt (dùng chung cho Slide 1, Standee, A4)."""
    with Image.open(st_path) as im:
        st = im.convert("RGB")
    p = st.crop((1580, 7160, 3543, 8380))
    pw, ph = p.size
    px = p.load()

    def is_sky(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        # Khe giữa cánh tay đầu bếp và hông điều dưỡng (x=1200..1270, y=800..1060)
        if 1200 <= x <= 1270 and 800 <= y <= 1060:
            return b >= 140 and (b - r) >= 48
        # Vùng áo blouse xanh của điều dưỡng: chỉ tách nền trời rất bão hòa xanh, không ăn vào áo
        if 1255 <= x <= 1695 and 435 <= y <= 1060:
            return (b >= 232 and g >= 196 and (b - r) >= 34) or (b >= 180 and (b - r) >= 96)
        if b < 160:
            return False
        return b >= 180 and g >= 150 and (b - r) >= 24

    bg = [[False] * pw for _ in range(ph)]
    q = deque()
    for x in range(pw):
        q.append((x, 0))
    for y in range(1065):
        q.append((0, y))
        q.append((pw - 1, y))
    for y in range(40, 440, 10):
        for x in range(20, pw - 20, 10):
            if is_sky(x, y):
                q.append((x, y))
    for x, y in [(1230, 880), (1235, 950), (1245, 1020), (1280, 430), (1600, 420)]:
        if is_sky(x, y):
            bg[y][x] = True
            q.append((x, y))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < pw and 0 <= ny < 1065 and not bg[ny][nx] and is_sky(nx, ny):
                bg[ny][nx] = True
                q.append((nx, ny))

    alpha = Image.new("L", (pw, ph), 255)
    apx = alpha.load()
    for y in range(ph):
        for x in range(pw):
            if bg[y][x]:
                apx[x, y] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    out = p.convert("RGBA")
    out.putalpha(alpha)
    out = out.crop((0, 0, pw, 1060))
    bbox = out.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    if bbox:
        out = out.crop((bbox[0], bbox[1], bbox[2], out.height))
    out.save(out_path, optimize=True)


def extract_assets(src_dir: str, force: bool = False, verbose: bool = True) -> None:
    os.makedirs(ASSET_DIR, exist_ok=True)

    # 1) Logo từ DOCX
    logo_out = os.path.join(ASSET_DIR, "logo.png")
    if force or not os.path.exists(logo_out):
        if _extract_logo(src_dir, logo_out) and verbose:
            print("  ✓ asset logo")

    # 2) Quả địa cầu + nhóm 5 người tách nền sạch từ Standee
    st_path = os.path.join(src_dir, STANDEE)
    if os.path.exists(st_path):
        globe_out = os.path.join(ASSET_DIR, "globe.png")
        if force or not os.path.exists(globe_out):
            _extract_globe_from_standee(st_path, globe_out)
            if verbose:
                print("  ✓ asset globe")
        people_out = os.path.join(ASSET_DIR, "people.png")
        if force or not os.path.exists(people_out):
            _extract_people_from_standee(st_path, people_out)
            if verbose:
                print("  ✓ asset people")
    elif verbose:
        print(f"  ! thiếu {STANDEE} → bỏ qua globe & people")

    # 3) Banner thành phố cho các thẻ
    for name, (fname, box, fade_end) in BANNER_SPECS.items():
        out = os.path.join(ASSET_DIR, name + ".png")
        if os.path.exists(out) and not force:
            continue
        src = os.path.join(src_dir, fname)
        if not os.path.exists(src):
            if verbose:
                print(f"  ! thiếu {fname} → bỏ qua {name}")
            continue
        with Image.open(src) as im:
            crop = im.crop(box).convert("RGBA")
            crop.putalpha(fade_mask(crop.size, "left", 0.0, fade_end))
            crop.save(out, optimize=True)
        if verbose:
            print(f"  ✓ asset {name}")


def load(name: str) -> Image.Image | None:
    path = os.path.join(ASSET_DIR, name + ".png")
    if not os.path.exists(path):
        return None
    return Image.open(path).convert("RGBA")
