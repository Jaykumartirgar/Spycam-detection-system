import cv2

def detect_camera():
    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()

    camera_found = False

    if ret:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        bright_spots = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY)[1]

        if bright_spots.sum() > 500000:
            camera_found = True

    cap.release()
    return camera_found