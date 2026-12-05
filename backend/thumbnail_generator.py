from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

WIDTH = 1280
HEIGHT = 720

# ---------- FONT ----------
def font(size, bold=True):
    paths = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

# ---------- SHADOW ----------
def draw_shadow(draw, pos, text, fnt, fill):
    x, y = pos
    for dx, dy in [(6,6),(4,4),(2,2)]:
        draw.text((x+dx,y+dy), text, font=fnt,
                  fill="black", stroke_width=5, stroke_fill="black")
    draw.text((x,y), text, font=fnt,
              fill=fill, stroke_width=4, stroke_fill="black")

# ---------- MAIN ----------
def create_thumbnail(
    image_path,
    output_path,
    headline,
    supporting_text="",
    **kwargs
):

    img = Image.open(image_path).convert("RGB")

    # Crop 16:9
    w, h = img.size
    target = WIDTH / HEIGHT

    if w / h > target:
        nw = int(h * target)
        left = (w - nw) // 2
        img = img.crop((left,0,left+nw,h))
    else:
        nh = int(w / target)
        top = (h - nh) // 2
        img = img.crop((0,top,w,top+nh))

    img = img.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)

    # Enhance
    img = ImageEnhance.Contrast(img).enhance(1.35)
    img = ImageEnhance.Color(img).enhance(1.2)
    img = ImageEnhance.Sharpness(img).enhance(1.25)

    # Blur left side for text readability
    blur = img.filter(ImageFilter.GaussianBlur(18))
    mask = Image.new("L", (WIDTH, HEIGHT), 0)
    m = ImageDraw.Draw(mask)
    m.rectangle((0,0,560,HEIGHT), fill=255)
    img = Image.composite(blur, img, mask)

    # Dark gradient
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0,0,0,0))
    od = ImageDraw.Draw(overlay)
    for i in range(560):
        alpha = int(210 * (1 - i/560))
        od.rectangle((i,0,i+1,HEIGHT), fill=(0,0,0,alpha))
    img = Image.alpha_composite(img.convert("RGBA"), overlay)

    draw = ImageDraw.Draw(img)

    # Headline
    text = (headline or "WATCH THIS").upper()
    size = 104
    while size > 52:
        f = font(size)
        if draw.textbbox((0,0), text, font=f, stroke_width=4)[2] < 500:
            break
        size -= 4

    draw_shadow(draw, (55,180), text, f, (255,255,255))

    # Accent bar
    draw.rounded_rectangle((55,320,250,332), radius=6, fill=(255,215,0))

    # Supporting text
    if supporting_text:
        sf = font(34)
        draw_shadow(draw, (55,345), supporting_text.upper(), sf, (240,240,240))

    # Glow around subject (right)
    glow = Image.new("RGBA", (WIDTH, HEIGHT), (0,0,0,0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((720,70,1260,690), fill=(255,255,255,40))
    glow = glow.filter(ImageFilter.GaussianBlur(40))
    img = Image.alpha_composite(img, glow)

    # Badge
    bd = ImageDraw.Draw(img)
    bd.rounded_rectangle((1040,35,1225,78), radius=18, fill=(255,0,0,230))
    bd.text((1070,45), "VIRAL", font=font(24), fill="white")

    img = img.convert("RGB")
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, quality=95)

    return {"success": True, "path": str(output_path)}