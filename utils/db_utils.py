"""
utils/db_utils.py
==================
Handles all MongoDB operations:
- Marking attendance
- Checking duplicate entries
- Generating attendance reports
"""

import logging
from datetime import datetime, date
from pymongo import MongoClient, ASCENDING
from pymongo.errors import ConnectionFailure, PyMongoError

logger = logging.getLogger("AttendanceSystem")

# ── MongoDB Connection ─────────────────────────────────────────────────────────
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME   = "attendance_db"
COL_NAME  = "attendance_records"

def get_collection():
    """Return the MongoDB attendance collection."""
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
        client.admin.command("ping")   # verify connection
        db = client[DB_NAME]
        collection = db[COL_NAME]
        # Ensure index for fast queries
        collection.create_index([("name", ASCENDING), ("date", ASCENDING)])
        return collection
    except ConnectionFailure as e:
        logger.error(f"MongoDB connection failed: {e}")
        raise


def mark_attendance(name: str) -> bool:
    """
    Insert an attendance record for the given student.
    Returns True on success, False on failure.
    """
    try:
        collection = get_collection()
        record = {
            "name":      name,
            "date":      date.today().isoformat(),          # "2025-07-15"
            "time":      datetime.now().strftime("%H:%M:%S"),
            "timestamp": datetime.now(),
            "status":    "Present",
        }
        result = collection.insert_one(record)
        logger.info(f"Attendance recorded for '{name}' | ID: {result.inserted_id}")
        return True
    except PyMongoError as e:
        logger.error(f"Failed to mark attendance for '{name}': {e}")
        return False


def already_marked_today(name: str) -> bool:
    """
    Check if the student has already been marked present today.
    Prevents duplicate entries in the same day.
    """
    try:
        collection = get_collection()
        today = date.today().isoformat()
        record = collection.find_one({"name": name, "date": today})
        return record is not None
    except PyMongoError as e:
        logger.error(f"DB query error for '{name}': {e}")
        return False


def get_attendance_report(target_date: str = None) -> str:
    """
    Return a formatted attendance report for a given date.
    Defaults to today if no date is provided.
    Format: YYYY-MM-DD
    """
    try:
        collection = get_collection()
        query_date = target_date or date.today().isoformat()
        records = list(collection.find({"date": query_date}, {"_id": 0}))

        if not records:
            return f"No attendance records found for {query_date}."

        lines = [f"\n{'='*40}", f"  Attendance Report — {query_date}", f"{'='*40}"]
        for i, r in enumerate(records, 1):
            lines.append(f"  {i:02d}. {r['name']:<20} | {r['time']} | {r['status']}")
        lines.append(f"{'='*40}")
        lines.append(f"  Total Present: {len(records)}")
        lines.append(f"{'='*40}\n")

        return "\n".join(lines)

    except PyMongoError as e:
        logger.error(f"Failed to fetch report: {e}")
        return "Error fetching report."


def get_all_records_for_student(name: str) -> list:
    """Return all attendance records for a specific student."""
    try:
        collection = get_collection()
        records = list(collection.find({"name": name}, {"_id": 0}).sort("timestamp", ASCENDING))
        return records
    except PyMongoError as e:
        logger.error(f"Failed to fetch records for '{name}': {e}")
        return []
