"""
Automatic Attendance Management System
=======================================
Uses OpenCV face recognition to mark attendance
and stores records in MongoDB with timestamps.

Author : A R Partha Sarathy
"""

import cv2
import os
import logging
from datetime import datetime
from utils.face_utils import load_known_faces, recognize_face
from utils.db_utils import mark_attendance, already_marked_today, get_attendance_report
from utils.logger import setup_logger

# ── Setup ─────────────────────────────────────────────────────────────────────
logger = setup_logger("AttendanceSystem")


def run_attendance():
    """Main loop: opens webcam, detects faces, marks attendance."""

    logger.info("Loading known faces from 'face_data/' directory...")
    known_encodings, known_names = load_known_faces("face_data")

    if not known_names:
        logger.error("No face data found. Please run register.py first to register students.")
        return

    logger.info(f"Loaded {len(known_names)} registered student(s): {known_names}")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        logger.error("Could not open webcam. Check your camera connection.")
        return

    logger.info("Webcam started. Press 'q' to quit, 'r' to view today's report.")

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    marked_this_session = set()  # avoid repeated DB calls in same session

    while True:
        ret, frame = cap.read()
        if not ret:
            logger.warning("Failed to grab frame. Retrying...")
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))

        for (x, y, w, h) in faces:
            face_roi = frame[y:y+h, x:x+w]
            name, confidence = recognize_face(face_roi, known_encodings, known_names)

            if name and confidence >= 0.5:
                color = (0, 255, 0)   # green — recognised
                label = f"{name} ({confidence:.0%})"

                if name not in marked_this_session:
                    if already_marked_today(name):
                        status = "Already marked"
                        logger.info(f"{name} already marked present today.")
                    else:
                        mark_attendance(name)
                        marked_this_session.add(name)
                        status = "Marked Present"
                        logger.info(f"Attendance marked for: {name}")

                    label = f"{name} | {status}"
            else:
                color = (0, 0, 255)   # red — unknown
                label = "Unknown"

            # Draw box and label
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.rectangle(frame, (x, y - 25), (x+w, y), color, -1)
            cv2.putText(frame, label, (x + 4, y - 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)

        # Overlay date/time
        now_str = datetime.now().strftime("%d-%b-%Y  %H:%M:%S")
        cv2.putText(frame, now_str, (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)

        cv2.imshow("Attendance System — Press Q to quit", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("r"):
            report = get_attendance_report()
            logger.info(f"Today's Report:\n{report}")

    cap.release()
    cv2.destroyAllWindows()
    logger.info("Attendance session ended.")


if __name__ == "__main__":
    run_attendance()
