from ultralytics import YOLO
import cv2
import os
import time
import json

# LOAD MODEL
model = YOLO("yolov8n.pt")

# SAVE PATH
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_PATH = os.path.join(BASE_DIR, "..", "static", "detections", "obstacle")

os.makedirs(SAVE_PATH, exist_ok=True)


# CAMERA
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("❌ Camera not working")
    exit()

print("✅ Camera started...")

last_saved = 0

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Frame not captured")
        break

    # 🔥 RUN MODEL WITH LOWER CONFIDENCE
    results = model(frame, conf=0.3)

    boxes = results[0].boxes

    detected = False

    # 🔥 STRONG DETECTION LOGIC
    if boxes is not None and len(boxes) > 0:
        detected = True
        print("🚨 Object detected!")
    else:
        print("✔ No object")

    # 🔥 SAVE IMAGE
    if detected and time.time() - last_saved > 2:
        filename = os.path.join(SAVE_PATH, f"obs_{int(time.time())}.jpg")
        success = cv2.imwrite(filename, frame)
        if success:
            print("✅ Image saved:", filename)
        else:
            print("❌ Failed to save image")
            last_saved = time.time()
    # 🔥 UPDATE STATUS JSON
    status = {
        "obstacle": "Object detected" if detected else "No obstacle",
        "risk": "HIGH" if detected else "SAFE",
        "env": "Normal",
        "weather": "28°C Sunny"
    }

    STATUS_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "status.json"))

    with open(STATUS_FILE, "w") as f:
        json.dump(status, f)

    # SHOW CAMERA
    annotated = results[0].plot()
    cv2.imshow("🚆 Obstacle Detection", annotated)

    # EXIT
    if cv2.waitKey(1) == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()