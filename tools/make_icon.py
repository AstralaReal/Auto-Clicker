"""Draws assets/icon.png and assets/icon.ico. Run once: python tools/make_icon.py"""

from pathlib import Path

from PIL import Image, ImageDraw

S = 1024  # draw large, then shrink for smooth edges
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((40, 40, S - 40, S - 40), radius=220, fill="#5b8cff")

# mouse pointer
u = 22
ox, oy = 400, 300
pts = [(0, 0), (0, 22), (5, 17.5), (9, 26), (13, 24.2), (9, 16), (16, 16)]
pointer = [(ox + x * u, oy + y * u) for x, y in pts]
d.polygon(pointer, fill="white", outline="#1a1d24")
d.line(pointer + [pointer[0]], fill="#1a1d24", width=26, joint="curve")

# click lines around the tip
for (x1, y1, x2, y2) in [(330, 230, 250, 150), (400, 200, 400, 95), (330, 300, 225, 300), (470, 230, 545, 155), (330, 370, 255, 445)]:
    d.line((x1, y1, x2, y2), fill="white", width=44)
    for (cx, cy) in ((x1, y1), (x2, y2)):
        d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill="white")

out = Path(__file__).resolve().parent.parent / "assets"
out.mkdir(exist_ok=True)
img.resize((256, 256), Image.LANCZOS).save(out / "icon.png")
img.save(out / "icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("wrote", out / "icon.png", out / "icon.ico")
