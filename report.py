"""
report.py
=========
View attendance reports from the terminal.

Usage:
    python report.py                  # Today's report
    python report.py 2025-07-15       # Specific date
    python report.py --student Partha # All records for a student
"""

import sys
from utils.db_utils import get_attendance_report, get_all_records_for_student
from utils.logger import setup_logger

logger = setup_logger("Report")


def main():
    args = sys.argv[1:]

    if "--student" in args:
        idx = args.index("--student")
        try:
            name = args[idx + 1]
        except IndexError:
            print("Usage: python report.py --student <Name>")
            return

        records = get_all_records_for_student(name)
        if not records:
            print(f"No records found for student: {name}")
            return

        print(f"\n{'='*45}")
        print(f"  All Attendance Records — {name}")
        print(f"{'='*45}")
        for i, r in enumerate(records, 1):
            print(f"  {i:02d}. Date: {r['date']}  |  Time: {r['time']}  |  {r['status']}")
        print(f"{'='*45}")
        print(f"  Total Days Present: {len(records)}")
        print(f"{'='*45}\n")

    else:
        target_date = args[0] if args else None
        report = get_attendance_report(target_date)
        print(report)


if __name__ == "__main__":
    main()
