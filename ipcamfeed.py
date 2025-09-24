import cv2
import os
from datetime import datetime

os.makedirs("screenshots", exist_ok = True)

cap = cv2.VideoCapture("rtsp://admin:123456@192.168.1.16:554/stream1")
while True:
    ret, frame = cap.read()
    if not ret:
        break
    cv2.imshow("Camera", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord('s'):
        filename = datetime.now().strftime("%Y%m%d_%H%M%S") + ".jpg"
        filepath = os.path.join("screenshots", filename)
        cv2.imwrite(filepath, frame)
        print(f"Saved: {filepath}")

    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
