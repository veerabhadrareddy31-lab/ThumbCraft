import cv2
from pathlib import Path


def extract_frames(
    video_path,
    output_dir,
    number_of_frames=12
):
    output_dir = Path(output_dir)
    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    cap = cv2.VideoCapture(
        str(video_path)
    )

    if not cap.isOpened():
        raise ValueError(
            "Could not open video."
        )

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    fps = float(
        cap.get(cv2.CAP_PROP_FPS)
    )

    duration = 0

    if fps > 0:
        duration = total_frames / fps

    if total_frames <= 0:
        cap.release()
        raise ValueError(
            "Could not read video frames."
        )

    frames = []

    # Select evenly spaced frames
    if number_of_frames == 1:
        positions = [0]
    else:
        positions = [
            int(
                i * (total_frames - 1)
                / (number_of_frames - 1)
            )
            for i in range(number_of_frames)
        ]

    for index, position in enumerate(
        positions,
        start=1
    ):

        cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            position
        )

        success, frame = cap.read()

        if not success or frame is None:
            print(
                f"⚠️ Could not read frame {index}"
            )
            continue

        timestamp = 0

        if fps > 0:
            timestamp = position / fps

        filename = (
            f"frame_{index:02d}.jpg"
        )

        frame_path = (
            output_dir / filename
        )

        saved = cv2.imwrite(
            str(frame_path),
            frame
        )

        if not saved:
            print(
                f"⚠️ Could not save {filename}"
            )
            continue

        frames.append(
            {
                "index": index,
                "timestamp": timestamp,
                "path": str(frame_path)
            }
        )

    cap.release()

    print(
        f"🎞️ Video duration: {duration:.2f}s"
    )

    print(
        f"📸 Successfully extracted: "
        f"{len(frames)} frames"
    )

    return frames