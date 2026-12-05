import cv2


face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)


def detect_faces(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(60, 60)
    )

    return faces


def calculate_face_score(frame):
    faces = detect_faces(frame)

    if len(faces) == 0:
        return 0, 0

    frame_height, frame_width = frame.shape[:2]

    largest_face_area = 0

    for (x, y, w, h) in faces:
        area = w * h

        if area > largest_face_area:
            largest_face_area = area

    frame_area = frame_width * frame_height

    face_ratio = largest_face_area / frame_area

    # Larger, clearly visible face gets a higher score
    face_score = min(face_ratio / 0.20, 1.0) * 100

    return round(face_score, 2), len(faces)