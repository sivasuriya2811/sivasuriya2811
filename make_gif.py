from PIL import Image, ImageDraw

base = Image.open("whoami.png").convert("RGBA")
w, h = base.size

# Crop out the outer transparent margin if needed
bbox = base.getbbox()
if bbox:
    base = base.crop(bbox)
    w, h = base.size

frames = []
# Reveal the text lines gradually from top to bottom
reveal_steps = [0.28, 0.38, 0.48, 0.58, 0.68, 0.78, 0.88, 1.0]

for ratio in reveal_steps:
    frame = Image.new("RGBA", (w, h), (10, 10, 10, 255))
    # Keep top window bar visible + reveal text progressively
    crop_h = int(h * ratio)
    visible_part = base.crop((0, 0, w, crop_h))
    frame.paste(visible_part, (0, 0), visible_part)
    
    # Cover unrevealed text area with matching dark card color (#181818)
    if ratio < 1.0:
        draw = ImageDraw.Draw(frame)
        draw.rectangle([int(w * 0.08), crop_h, int(w * 0.92), int(h * 0.90)], fill=(24, 24, 24, 255))
    frames.append(frame.convert("P", palette=Image.ADAPTIVE))

# Hold the final completed frame longer
for _ in range(8):
    frames.append(frames[-1])

frames[0].save("whoami.gif", save_all=True, append_images=frames[1:], duration=220, loop=0)
print("Done! Saved whoami.gif")
