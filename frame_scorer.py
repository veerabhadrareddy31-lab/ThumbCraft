import cv2


def calculate_frame_score(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # 1. Sharpness
    sharpness = cv2.Laplacian(
        gray,
        cv2.CV_64F
    ).var()

    # 2. Brightness
    brightness = gray.mean()

    # 3. Contrast
    contrast = gray.std()

    # Normalize sharpness
    sharpness_score = min(sharpness / 500, 1.0)

    # Best brightness is around 120-180
    if 100 <= brightness <= 190:
        brightness_score = 1.0
    else:
        brightness_score = 0.5

    # Normalize contrast
    contrast_score = min(contrast / 80, 1.0)

    # Final score
    final_score = (
        sharpness_score * 0.5
        + brightness_score * 0.2
        + contrast_score * 0.3
    )

    return round(final_score * 100, 2)