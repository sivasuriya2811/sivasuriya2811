from PIL import Image, ImageDraw, ImageFont

categories = [
    ("LANGUAGES", [("JV", "Java"), ("PY", "Python"), ("JS", "JavaScript"), ("DB", "SQL")]),
    ("FRONTEND", [("H5", "HTML5"), ("C3", "CSS3"), ("RE", "React")]),
    ("BACKEND & DB", [("FA", "FastAPI"), ("ND", "Node.js"), ("EX", "Express"), ("MY", "MySQL"), ("PG", "PostgreSQL")]),
    ("AI & DEVOPS", [("GM", "Gemini AI"), ("GT", "Git"), ("GH", "GitHub"), ("DK", "Docker")]),
]

W, H = 900, 390
BG = (16, 16, 16)
CARD_BG = (24, 24, 24)
BORDER_DIM = (58, 50, 25)
GOLD = (229, 184, 75)
BRIGHT_GOLD = (255, 223, 100)
WHITE = (242, 242, 242)
MUTED = (140, 140, 140)

try:
    cat_font = ImageFont.truetype("consolab.ttf", 14)
    icon_font = ImageFont.truetype("consolab.ttf", 14)
    label_font = ImageFont.truetype("consola.ttf", 16)
except Exception:
    cat_font = ImageFont.load_default(size=14)
    icon_font = ImageFont.load_default(size=14)
    label_font = ImageFont.load_default(size=16)

# Pre-calculate pill positions
pills = []
row_y = 26
for cat_name, items in categories:
    cur_x = 32
    pill_y = row_y + 24
    for badge, name in items:
        pw = 54 + len(name) * 10
        pills.append((cat_name, row_y, cur_x, pill_y, pw, 40, badge, name))
        cur_x += pw + 14
    row_y += 90

frames = []
total_steps = 36

for step in range(total_steps):
    # Sweeping spotlight position across the width of the card
    sweep_x = int(-150 + (W + 300) * (step / total_steps))
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([2, 2, W - 3, H - 3], radius=14, outline=BORDER_DIM, width=2)

    # Draw category headers
    drawn_cats = set()
    for cat_name, ry, *_ in pills:
        if cat_name not in drawn_cats:
            draw.text((32, ry), f"// {cat_name}", fill=MUTED, font=cat_font)
            drawn_cats.add(cat_name)

    # Draw each tool pill with dynamic gold glow when the spotlight passes over it
    for _, _, px, py, pw, ph, badge, name in pills:
        center_x = px + pw // 2
        dist = abs(center_x - sweep_x)
        is_lit = dist < 110

        outline_col = BRIGHT_GOLD if is_lit else BORDER_DIM
        fill_col = (36, 31, 16) if is_lit else CARD_BG
        badge_bg = BRIGHT_GOLD if is_lit else GOLD
        text_col = BRIGHT_GOLD if is_lit else WHITE

        draw.rounded_rectangle([px, py, px + pw, py + ph], radius=9, fill=fill_col, outline=outline_col, width=2 if is_lit else 1)
        # Icon square on the left of the pill
        draw.rounded_rectangle([px + 6, py + 6, px + 38, py + ph - 6], radius=6, fill=badge_bg)
        draw.text((px + 13, py + 12), badge, fill=(15, 15, 15), font=icon_font)
        # Tool name
        draw.text((px + 46, py + 11), name, fill=text_col, font=label_font)

    frames.append(img.convert("P", palette=Image.ADAPTIVE))

frames[0].save("tech_arsenal.gif", save_all=True, append_images=frames[1:], duration=65, loop=0)
print("Saved tech_arsenal.gif!")
