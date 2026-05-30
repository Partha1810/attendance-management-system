"""
register.py
===========
Register a new student's face into the system.
Run this once per student before using main.py.

Usage:
    python register.py
"""

import cv2
import os
import pickle
import logging
from utils.face_utils import compute_encoding
from utils.logger import setup_logger

logger = setup_logger("Register")


def register_student():
    name = input("Enter student name: ").strip()
    if not name:
        logger.error("Name cannot be empty.")
        return

    save_dir = os.path.join("face_data", name)
    os.makedirs(save_dir, exist_ok=True)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        logger.error("Could not open webcam.")
        return

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    logger.info(f"Capturing face samples for '{name}'. Look at the camera.")
    logger.info("Press SPACE to capture a sample. Need 5 samples. Press Q to quit.")

    samples = []
    count = 0
    required = 5

    while count < required:
        ret, frame = cap.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(80, 80))

        display = frame.copy()
        for (x, y, w, h) in faces:
            cv2.rectangle(display, (x, y), (x+w, y+h), (0, 255, 0), 2)

        cv2.putText(display, f"Samples captured: {count}/{required}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.putText(display, "SPACE = capture | Q = quit",
                    (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
        cv2.imshow("Register Student", display)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord(" ") and len(faces) == 1:
            x, y, w, h = faces[0]
            face_roi = frame[y:y+h, x:x+w]
            encoding = compute_encoding(face_roi)
            if encoding is not None:
                samples.append(encoding)
                count += 1
                logger.info(f"Sample {count}/{required} captured.")
            else:
                logger.warning("Could not compute encoding. Try again.")

    cap.release()
    cv2.destroyAllWindows()

    if samples:
        # Average all sample encodings for robustness
        import numpy as np
        avg_encoding = np.mean(samples, axis=0)
        encoding_path = os.path.join(save_dir, "encoding.pkl")
        with open(encoding_path, "wb") as f:
            pickle.dump(avg_encoding, f)
        logger.info(f"Student '{name}' registered successfully. Data saved to {encoding_path}")
    else:
        logger.error("No samples captured. Registration failed.")


if __name__ == "__main__":
    register_student()
