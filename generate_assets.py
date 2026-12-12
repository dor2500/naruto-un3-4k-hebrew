import os
import re
from PIL import Image, ImageDraw, ImageFont

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


def rtl(text: str) -> str:
    """Reorder Hebrew text visually for Pillow (which draws LTR without libraqm)."""
    # Split into runs of Hebrew vs non-Hebrew (keep numbers/Latin LTR)
    # Reverse the overall word/segment order if the string starts with Hebrew
    tokens = re.findall(r"[\u0590-\u05FF\"'״׳\-]+|[^\u0590-\u05FF]+", text)
    out = []
    for tok in reversed(tokens):
        if re.search(r"[\u0590-\u05FF]", tok):
            out.append(tok[::-1])
        else:
            out.append(tok.strip() if False else tok)
    return "".join(out)


def get_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\tahomabd.ttf" if bold else r"C:\Windows\Fonts\tahoma.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_gradient(img: Image.Image, c1, c2):
    w, h = img.size
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))


def create_icon():
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded dark background
    draw.rounded_rectangle([8, 8, 248, 248], radius=48, fill=(18, 20, 32, 255), outline=(255, 115, 20, 255), width=8)
    # Inner orange glow ring
    draw.ellipse([36, 36, 220, 220], outline=(255, 140, 30, 220), width=6)
    draw.ellipse([54, 54, 202, 202], fill=(28, 32, 52, 255), outline=(255, 180, 60, 180), width=3)

    # Spiral/Rasengan-style swirl
    for i in range(0, 360, 45):
        draw.arc([68, 68, 188, 188], start=i, end=i + 25, fill=(56, 189, 248, 230), width=5)

    # Center "4K" text
    f_big = get_font(68, bold=True)
    bbox = draw.textbbox((0, 0), "4K", font=f_big)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size - tw) // 2, (size - th) // 2 - 14), "4K", font=f_big, fill=(255, 130, 20, 255))

    # Bottom mini badge "UN3"
    f_small = get_font(26, bold=True)
    bbox2 = draw.textbbox((0, 0), "UN3 HE", font=f_small)
    tw2 = bbox2[2] - bbox2[0]
    draw.text(((size - tw2) // 2, 165), "UN3 HE", font=f_small, fill=(240, 244, 255, 255))

    ico_path = os.path.join(ASSETS_DIR, "app.ico")
    img.save(ico_path, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    img.save(os.path.join(ASSETS_DIR, "icon_256.png"))
    print("Created:", ico_path)


def create_banner():
    w, h = 1280, 720
    img = Image.new("RGB", (w, h))
    draw_gradient(img, (12, 14, 26), (34, 20, 42))
    draw = ImageDraw.Draw(img, "RGBA")

    # Decorative Naruto-orange & Rasengan-blue energy arcs
    draw.ellipse([780, -120, 1420, 520], fill=(255, 106, 0, 35), outline=(255, 125, 20, 120), width=4)
    draw.ellipse([860, -40, 1340, 440], outline=(56, 189, 248, 90), width=3)
    draw.ellipse([-140, 420, 340, 900], fill=(56, 189, 248, 25), outline=(56, 189, 248, 80), width=3)

    # Top badge
    draw.rounded_rectangle([840, 55, 1210, 108], radius=24, fill=(255, 106, 0, 230))
    f_badge = get_font(26, bold=True)
    badge_txt = rtl("מהדורת 4K בעברית מלאה")
    bb = draw.textbbox((0, 0), badge_txt, font=f_badge)
    draw.text((840 + (370 - (bb[2] - bb[0])) // 2, 65), badge_txt, font=f_badge, fill=(255, 255, 255, 255))

    # Main Title
    f_title = get_font(62, bold=True)
    t1 = "NARUTO: ULTIMATE NINJA 3"
    draw.text((70, 130), t1, font=f_title, fill=(255, 255, 255, 255))

    f_heb_title = get_font(54, bold=True)
    t2 = rtl("נארוטו: אולטימייט נינג'ה 3")
    bb2 = draw.textbbox((0, 0), t2, font=f_heb_title)
    draw.text((w - 70 - (bb2[2] - bb2[0]), 220), t2, font=f_heb_title, fill=(255, 145, 35, 255))

    # Feature Cards
    cards = [
        ("4K 2160p", "רזולוציית 4K חדה + 60FPS + מסך רחב 16:9"),
        ("מקלדת ועכבר", "תמיכה מלאה במקלדת ועכבר + תמיכה בשלט"),
        ("42 דמויות", "כל 42 הדמויות פתוחות מההתחלה + צ'יט מובנה"),
        ("לאנצ'ר בעברית", "הפעלה בקליק אחד עם תצורת PCSX2 מותאמת"),
    ]
    f_card_t = get_font(26, bold=True)
    f_card_d = get_font(20, bold=False)

    card_w, card_h = 540, 110
    positions = [(70, 340), (670, 340), (70, 480), (670, 480)]
    for (cx, cy), (title, desc) in zip(positions, cards):
        draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=18, fill=(24, 28, 46, 225), outline=(255, 120, 30, 140), width=2)
        rt = rtl(title) if re.search(r"[\u0590-\u05FF]", title) else title
        rd = rtl(desc)
        bt = draw.textbbox((0, 0), rt, font=f_card_t)
        bd = draw.textbbox((0, 0), rd, font=f_card_d)
        draw.text((cx + card_w - 24 - (bt[2] - bt[0]), cy + 16), rt, font=f_card_t, fill=(255, 155, 50, 255))
        draw.text((cx + card_w - 24 - (bd[2] - bd[0]), cy + 60), rd, font=f_card_d, fill=(220, 228, 245, 255))

    # Footer
    f_foot = get_font(20, bold=False)
    foot = "SLUS-21727  |  PCSX2 4K Enhanced Launcher  |  GitHub Release"
    draw.text((70, 645), foot, font=f_foot, fill=(150, 165, 195, 255))

    out_path = os.path.join(ASSETS_DIR, "banner.png")
    img.save(out_path)
    print("Created:", out_path)


def create_controls_map():
    w, h = 1280, 720
    img = Image.new("RGB", (w, h))
    draw_gradient(img, (15, 18, 30), (22, 28, 46))
    draw = ImageDraw.Draw(img, "RGBA")

    f_title = get_font(44, bold=True)
    title = rtl("מפת מקשים: מקלדת ועכבר (Naruto UN3)")
    bt = draw.textbbox((0, 0), title, font=f_title)
    draw.text(((w - (bt[2] - bt[0])) // 2, 36), title, font=f_title, fill=(255, 145, 35, 255))

    rows = [
        ("W / A / S / D", "תנועה (Left Stick)"),
        ("חצים (Arrows)", "ניווט תפריטים (D-Pad)"),
        ("קליק שמאלי / J", "תקיפה (O / Circle)"),
        ("קליק ימני / L", "קונאי / שוריקן (Square)"),
        ("רווח (Space) / K", "קפיצה / דאש (X / Cross)"),
        ("E / I", "צ'אקרה / ג'וטסו אולטימטיבי (Triangle)"),
        ("Shift / Q", "הגנה / טכניקת החלפה (L1 / R1)"),
        ("1 / 2", "שימוש בחפצים (L2 / R2)"),
        ("Enter / Esc", "התחלה / השהייה (Start / Pause)"),
    ]

    f_key = get_font(24, bold=True)
    f_desc = get_font(24, bold=False)
    y = 120
    for key, desc in rows:
        draw.rounded_rectangle([140, y, 1140, y + 54], radius=12, fill=(28, 34, 54, 230), outline=(70, 90, 130, 150), width=1)
        # Key pill on left
        draw.rounded_rectangle([160, y + 8, 460, y + 46], radius=8, fill=(255, 115, 20, 220))
        rk = rtl(key) if re.search(r"[\u0590-\u05FF]", key) else key
        bk = draw.textbbox((0, 0), rk, font=f_key)
        draw.text((160 + (300 - (bk[2] - bk[0])) // 2, y + 12), rk, font=f_key, fill=(255, 255, 255, 255))

        # Hebrew description on right
        rd = rtl(desc)
        bd = draw.textbbox((0, 0), rd, font=f_desc)
        draw.text((1115 - (bd[2] - bd[0]), y + 12), rd, font=f_desc, fill=(235, 240, 255, 255))
        y += 62

    out_path = os.path.join(ASSETS_DIR, "controls_map.png")
    img.save(out_path)
    print("Created:", out_path)


if __name__ == "__main__":
    create_icon()
    create_banner()
    create_controls_map()
