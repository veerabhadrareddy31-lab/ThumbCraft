from PIL import Image, ImageEnhance, ImageFilter, ImageDraw, ImageFont
import cv2
import os


def create_thumbnail(
    frame_path,
    output_path,
    title="YOUR VIDEO TITLE"
):
    # Open image
    image = Image.open(frame_path).convert("RGB")

    # --------------------------------
    # 1. Resize to YouTube thumbnail
    # --------------------------------
    target_width = 1280
    target_height = 720

    image_ratio = image.width / image.height
    target_ratio = target_width / target_height

    if image_ratio > target_ratio:
        new_height = target_height
        new_width = int(new_height * image_ratio)
    else:
        new_width = target_width
        new_height = int(new_width / image_ratio)

    image = image.resize(
        (new_width, new_height),
        Image.Resampling.LANCZOS
    )

    # --------------------------------
    # 2. Center crop
    # --------------------------------
    left = (new_width - target_width) // 2
    top = (new_height - target_height) // 2

    image = image.crop(
        (
            left,
            top,
            left + target_width,
            top + target_height
        )
    )

    # --------------------------------
    # 3. Improve contrast
    # --------------------------------
    contrast = ImageEnhance.Contrast(image)
    image = contrast.enhance(1.25)

    # Improve color
    color = ImageEnhance.Color(image)
    image = color.enhance(1.15)

    # Slight sharpness
    sharpness = ImageEnhance.Sharpness(image)
    image = sharpness.enhance(1.2)

    # --------------------------------
    # 4. Add dark gradient
    # --------------------------------
    overlay = Image.new(
        "RGBA",
        image.size,
        (0, 0, 0, 0)
    )

    draw = ImageDraw.Draw(overlay)

    for y in range(target_height):
        alpha = int(
            150 * (1 - y / target_height)
        )

        draw.line(
            [(0, y), (target_width, y)],
            fill=(0, 0, 0, alpha)
        )

    image = Image.alpha_composite(
        image.convert("RGBA"),
        overlay
    )

    # --------------------------------
    # 5. Add title
    # --------------------------------
    draw = ImageDraw.Draw(image)

    font_size = 90

    font_paths = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/Arial_Bold.ttf"
    ]

    font = None

    for path in font_paths:
        if os.path.exists(path):
            font = ImageFont.truetype(
                path,
                font_size
            )
            break

    if font is None:
        font = ImageFont.load_default()

    # Limit title length
    title = title.upper()[:35]

    # Text position
    x = 60
    y = 70

    # Shadow
    draw.text(
        (x + 5, y + 5),
        title,
        font=font,
        fill="black"
    )

    # Main text
    draw.text(
        (x, y),
        title,
        font=font,
        fill="white",
        stroke_width=3,
        stroke_fill="black"
    )

    # --------------------------------
    # 6. Save
    # --------------------------------
    image = image.convert("RGB")

    image.save(
        output_path,
        "JPEG",
        quality=95
    )

    return output_path