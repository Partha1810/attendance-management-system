# Automatic Attendance Management System

An AI-based facial recognition attendance system built with Python, OpenCV, and MongoDB.
Detects student faces in real-time via webcam and automatically marks attendance with timestamps.

---

## Features

- Real-time face detection and recognition via webcam
- Automatic attendance marking with date and time
- MongoDB storage — no duplicate entries per day
- Daily attendance reports via terminal
- Full logging to console and log files
- Student registration with multi-sample face encoding

---

## Project Structure

```
attendance_system/
├── main.py            # Run attendance session
├── register.py        # Register a new student
├── report.py          # View attendance reports
├── requirements.txt
├── face_data/         # Stores face encodings (auto-created)
├── logs/              # Daily log files (auto-created)
└── utils/
    ├── face_utils.py  # Face encoding & recognition logic
    ├── db_utils.py    # MongoDB operations
    └── logger.py      # Logging configuration
```

---

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Start MongoDB
Make sure MongoDB is running locally on port 27017.
```bash
# On Linux/Mac
sudo systemctl start mongod

# On Windows — start MongoDB service from Services panel
```

### 3. Register Students
Run this once per student before starting attendance:
```bash
python register.py
```
- Enter the student's name when prompted
- Look at the camera
- Press **SPACE** to capture 5 face samples
- Press **Q** to quit

### 4. Run Attendance
```bash
python main.py
```
- The system will automatically detect and recognize faces
- Attendance is marked once per student per day
- Press **R** to print today's report in terminal
- Press **Q** to quit

### 5. View Reports
```bash
# Today's report
python report.py

# Specific date
python report.py 2025-07-15

# All records for a student
python report.py --student Partha
```

---

## MongoDB Schema

**Database:** `attendance_db`  
**Collection:** `attendance_records`

```json
{
  "name":      "Partha",
  "date":      "2025-07-15",
  "time":      "09:32:11",
  "timestamp": "2025-07-15T09:32:11",
  "status":    "Present"
}
```

---

## Technologies Used

- **Python** — core language
- **OpenCV** — face detection (Haar Cascade) and webcam feed
- **scikit-learn** — cosine similarity for face matching
- **NumPy** — face encoding as numerical vectors
- **PyMongo** — MongoDB integration

---

## Future Improvements

- Replace cosine similarity with `face_recognition` (dlib) for higher accuracy
- Add a web dashboard using FastAPI + React
- SMS/email notification on attendance marked
- Export reports to Excel/PDF
