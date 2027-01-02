"""Figure 1 of "India's visa policy reforms" (2018/01), redrawn: the same words and the same changes, no personal details."""
import sys
from PIL import Image, ImageDraw, ImageFont
K = 2; W, H = 1600, 1830
PAPER, SHEET, INK, SAND, PALE, RED, YEL = "#F1E9D6", "#FFFEFA", "#161615", "#C3B797", "#DDD2B8", "#843C35", "#FFCE00"
SAGE, BLUSH = "#CFDDD0", "#F3D6CC"
F = "assets/fonts/"
def font(kind, size):
    f = ImageFont.truetype(F + {"r": "Spectral-Regular.ttf", "m": "Spectral-Medium.ttf", "s": "PublicSans-SemiBold.ttf", "v": "PublicSans-Variable.ttf"}[kind], size * K)
    if kind == "v": f.set_variation_by_axes([400])
    return f
im = Image.new("RGB", (W * K, H * K), PAPER); d = ImageDraw.Draw(im)
box = lambda x, y, w, h, c, o=None, t=0: d.rectangle([x * K, y * K, (x + w) * K - 1, (y + h) * K - 1], fill=c, outline=o, width=t * K)
def text(x, y, s, f, c=INK, anchor="ls"):
    d.text((x * K, y * K), s, font=f, fill=c, anchor=anchor); return d.textlength(s, font=f) / K
def strike(x, y, w): box(x - 8, y - 17, w + 16, 6, RED)
B, R, L = font("s", 42), font("v", 42), font("s", 26)

# the letter
box(60, 60, 1480, 920, SHEET)
text(110, 150, "INDIAN e-VISA", font("s", 52))
text(110, 212, "Electronic Travel Authorization (ETA)", font("m", 46))
box(110, 246, 1380, 4, INK)
text(110, 326, "Dear", font("r", 44)); box(214, 296, 420, 34, INK)
rows = [("Application Id", None), ("Passport Number", None), ("Application Status", "GRANTED"), ("Visa Number", None),
        ("Visa Type", "e-Visa"), ("Service name", "eTOURIST VISA"), ("No. of Entries", "Double")]
y = 416; vx = 570
for a, v in rows:
    c = "#6F6F69" if a in ("Service name",) else INK
    w = text(110, y, a, B, c)
    if v is None: box(vx, y - 31, 300, 34, INK)
    else:
        q = text(vx, y, v, R, "#6F6F69" if a in ("Service name", "No. of Entries") else INK)
        if a == "Service name":
            strike(110, y, w); strike(vx, y, q)
            y += 70; box(90, y - 46, 1420, 120, BLUSH); text(110, y, "Purpose of Visit", B, RED)
            text(vx, y, "Participate in a Yoga Programme", B, RED); y += 54; text(vx, y, "(Tourism)", B, RED); y += 14
        if a == "No. of Entries":
            strike(vx, y, q); box(vx + q + 28, y - 44, 153, 60, BLUSH); text(vx + q + 48, y, "Triple", B, RED)
    y += 64 if a != "No. of Entries" else 0
# the photograph: a plain figure built of squares
px, py, u = 1224, 296, 19
box(px, py, 14 * u, 17 * u, PALE)
for x, yy, w, h in ((5, 3, 4, 1), (4, 4, 6, 4), (5, 8, 4, 1), (6, 9, 2, 2), (4, 11, 6, 1), (3, 12, 8, 1), (2, 13, 10, 4)):
    box(px + x * u, py + yy * u, w * u, h * u, INK)

# the stamp
sy = 1030
box(60, sy, 1480, 740, SAGE); box(90, sy + 30, 1420, 680, None, INK, 6)
text(130, sy + 112, "BUREAU OF IMMIGRATION INDIA", font("s", 52))
w = text(130, sy + 192, "e-Visa", font("s", 50))
q = text(130 + w + 24, sy + 192, "(Tourist/Medical/Business)", font("v", 46), "#4D5A50"); strike(130 + w + 24, sy + 192, q)
text(130, sy + 276, "Visa No.", B); box(570, sy + 245, 380, 34, INK)
text(130, sy + 356, "Visa issue date", B); text(570, sy + 356, "14 JUL 2017", R)
text(130, sy + 436, "Visa Expiry Date", B); text(570, sy + 436, "11 Sept 2017", R)
text(1440, sy + 276, "A", font("s", 50), anchor="rs"); text(1440, sy + 336, "03", font("s", 50), anchor="rs")
w = text(130, sy + 530, "No. of entries permitted", B)
x = 130 + w + 50
q = text(x, sy + 530, "Two", R, "#4D5A50"); strike(x, sy + 530, q)
text(x + q + 30, sy + 530, "Three", B)
text(130, sy + 640, "Entries availed", B)
for i, s in enumerate(("1st", "2nd", "3rd")):
    bx = 570 + i * 170
    box(bx, sy + 586, 140, 80, None, INK, 5); d.text(((bx + 70) * K, (sy + 627) * K), s, font=R, fill=INK, anchor="mm")
text(1470, sy + 640, "NEW DELHI", B, anchor="rs")
out = im.resize((W, H), Image.LANCZOS); out.save(sys.argv[1])
