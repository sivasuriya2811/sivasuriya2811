from PIL import Image, ImageDraw
import numpy as np

base = Image.open("whoami.png").convert("RGBA")
bbox = base.getbbox()
if bbox:
    base = base.crop(bbox)

w, h = base.size
arr = np.array(base)

# Sample the exact dark card background color inside the terminal window
bg_color = tuple(int(c) for c in arr[int(h * 0.25), int(w * 0.85)])

# Cover the 3 macOS window circles on the top-left of the terminal card
draw_base = ImageDraw.Draw(base)
draw_base.rectangle([int(w * 0.02), int(h * 0.03), int(w * 0.16), int(h * 0.16)], fill=bg_color)
arr = np.array(base)

# Use wide margins inside the card border so zero characters ever peek out
top_y = int(h * 0.18)
bot_y = int(h * 0.94)
left_x = int(w * 0.025)
right_x = int(w * 0.975)

# Automatically detect vertical row bands where text exists
text_region = arr[top_y:bot_y, left_x:right_x, :3]
diff = np.abs(text_region.astype(int) - np.array(bg_color[:3])).sum(axis=2)
row_has_text = (diff > 25).any(axis=1)

lines = []
in_line = False
start_r = 0
for r, active in enumerate(row_has_text):
    if active and not in_line:
        in_line = True
        start_r = r
    elif not active and in_line:
        in_line = False
        if r - start_r >= 4:
            lines.append((top_y + start_r - 3, top_y + r + 3))

frames = []

# 1. Start with a completely empty terminal window (5 frames)
empty = base.copy()
draw = ImageDraw.Draw(empty)
draw.rectangle([left_x, top_y, right_x, bot_y], fill=bg_color)
for _ in range(5):
    frames.append(empty.convert("P", palette=Image.ADAPTIVE))

# 2. Type each line left-to-right with a gold cursor
last_cursor_box = None
for line_idx, (y1, y2) in enumerate(lines):
    line_strip = diff[y1 - top_y : y2 - top_y, :]
    col_has_text = (line_strip > 25).any(axis=0)
    active_cols = np.where(col_has_text)[0]
    if len(active_cols) == 0:
        continue
    min_c, max_c = int(active_cols[0]), int(active_cols[-1]) + 2

    step = max(8, (max_c - min_c) // 22)
    for cur_c in range(min_c, max_c + step, step):
        cur_x = min(left_x + cur_c, left_x + max_c, right_x - 1)
        frame = base.copy()
        draw = ImageDraw.Draw(frame)

        # Hide everything below the current line completely (from left_x to right_x)
        if y2 + 1 < bot_y:
            draw.rectangle([left_x, y2 + 1, right_x, bot_y], fill=bg_color)
        # Hide the untyped right portion of the current line
        if cur_x < right_x:
            draw.rectangle([cur_x, y1, right_x, y2 + 1], fill=bg_color)
        # Draw the glowing gold typing cursor right at the tip
        cursor_box = [cur_x + 2, y1 + 1, cur_x + 11, y2 - 1]
        draw.rectangle(cursor_box, fill=(255, 215, 0, 255))
        last_cursor_box = cursor_box

        frames.append(frame.convert("P", palette=Image.ADAPTIVE))

# 3. Blink the gold cursor at the end of the final line
for blink in range(14):
    frame = base.copy()
    if blink % 2 == 0 and last_cursor_box:
        draw = ImageDraw.Draw(frame)
        draw.rectangle(last_cursor_box, fill=(255, 215, 0, 255))
    frames.append(frame.convert("P", palette=Image.ADAPTIVE))

frames[0].save("whoami.gif", save_all=True, append_images=frames[1:], duration=55, loop=0)
print("Done! Saved clean typing animation to whoami.gif")
