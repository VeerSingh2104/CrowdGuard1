import cv2

for i in range(6):
    cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)

    if cap.isOpened():
        ret, frame = cap.read()

        print(f"Camera {i}: Opened={cap.isOpened()}, Frame={ret}")

    cap.release()