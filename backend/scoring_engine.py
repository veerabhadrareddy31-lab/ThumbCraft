import cv2
import numpy as np


def clamp(value, minimum=0, maximum=100):
    return max(minimum, min(maximum, value))


def sharpness_score(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    edges = cv2.Canny(gray, 80, 160)

    edge_ratio = np.count_nonzero(edges) / edges.size

    return clamp(edge_ratio * 1000)


def contrast_score(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    contrast = float(np.std(gray))

    return clamp((contrast / 64) * 100)


def brightness_score(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    brightness = float(np.mean(gray))

    distance = abs(brightness - 135)

    return clamp(
        100 - (distance / 135 * 100)
    )


def color_score(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    saturation = float(
        np.mean(hsv[:, :, 1])
    )

    return clamp(
        (saturation / 150) * 100
    )


def visual_activity_score(image):
    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    edges = cv2.Canny(
        gray,
        50,
        150
    )

    activity = (
        np.count_nonzero(edges)
        / edges.size
    )

    return clamp(activity * 800)


def composition_score(image):
    height, width = image.shape[:2]

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    edges = cv2.Canny(
        gray,
        80,
        160
    )

    regions = []

    for row in range(3):
        for col in range(3):

            y1 = row * height // 3
            y2 = (row + 1) * height // 3

            x1 = col * width // 3
            x2 = (col + 1) * width // 3

            region = edges[y1:y2, x1:x2]

            if region.size > 0:
                regions.append(
                    np.count_nonzero(region)
                    / region.size
                )

    if not regions:
        return 50

    return clamp(
        np.mean(regions) * 900
    )


def calculate_frame_score(image_path):

    image = cv2.imread(
        str(image_path)
    )

    if image is None:
        raise ValueError(
            f"Could not read image: {image_path}"
        )

    sharpness = sharpness_score(image)
    contrast = contrast_score(image)
    brightness = brightness_score(image)
    color = color_score(image)
    visual_activity = visual_activity_score(image)
    composition = composition_score(image)

    total = (
        sharpness * 0.25
        + contrast * 0.20
        + brightness * 0.15
        + color * 0.15
        + visual_activity * 0.15
        + composition * 0.10
    )

    return {
        "score": round(clamp(total), 1),
        "sharpness": round(sharpness, 1),
        "contrast": round(contrast, 1),
        "brightness": round(brightness, 1),
        "color": round(color, 1),
        "visual_activity": round(
            visual_activity,
            1
        ),
        "composition": round(
            composition,
            1
        ),
    }


def score_frames(frames):

    scored_frames = []

    for frame in frames:

        result = calculate_frame_score(
            frame["path"]
        )

        scored_frames.append({
            **frame,
            **result
        })

    scored_frames.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    for rank, frame in enumerate(
        scored_frames,
        start=1
    ):
        frame["rank"] = rank

    return scored_frames