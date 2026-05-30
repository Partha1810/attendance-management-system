"""
utils/face_utils.py
====================
Handles face encoding computation and recognition
using OpenCV and scikit-learn cosine similarity.
"""

import os
import cv2
import pickle
import logging
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger("AttendanceSystem")


def compute_encoding(face_roi: np.ndarray) -> np.ndarray | None:
    """
    Compute a simple feature vector (encoding) for a face ROI.
    Uses resized + flattened grayscale as a lightweight descriptor.
    For production, replace with face_recognition library (dlib-based).
    """
    try:
        gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        resized = cv2.resize(gray, (64, 64))
        normalized = resized.astype("float32") / 255.0
        encoding = normalized.flatten()
        return encoding
    except Exception as e:
        logger.error(f"Error computing face encoding: {e}")
        return None


def load_known_faces(face_data_dir: str) -> tuple[list, list]:
    """
    Load all saved face encodings from the face_data directory.
    Returns (list_of_encodings, list_of_names).
    """
    encodings = []
    names = []

    if not os.path.exists(face_data_dir):
        logger.warning(f"Face data directory '{face_data_dir}' not found.")
        return encodings, names

    for student_name in os.listdir(face_data_dir):
        student_dir = os.path.join(face_data_dir, student_name)
        encoding_file = os.path.join(student_dir, "encoding.pkl")

        if os.path.isfile(encoding_file):
            try:
                with open(encoding_file, "rb") as f:
                    encoding = pickle.load(f)
                encodings.append(encoding)
                names.append(student_name)
                logger.debug(f"Loaded encoding for: {student_name}")
            except Exception as e:
                logger.error(f"Failed to load encoding for {student_name}: {e}")

    return encodings, names


def recognize_face(
    face_roi: np.ndarray,
    known_encodings: list,
    known_names: list,
    threshold: float = 0.75
) -> tuple[str | None, float]:
    """
    Compare a detected face ROI against known encodings.
    Returns (name, confidence) or (None, 0.0) if no match.
    """
    if not known_encodings:
        return None, 0.0

    encoding = compute_encoding(face_roi)
    if encoding is None:
        return None, 0.0

    encoding_2d = encoding.reshape(1, -1)
    known_2d = np.array(known_encodings)

    similarities = cosine_similarity(encoding_2d, known_2d)[0]
    best_idx = int(np.argmax(similarities))
    best_score = float(similarities[best_idx])

    if best_score >= threshold:
        return known_names[best_idx], best_score

    return None, best_score
