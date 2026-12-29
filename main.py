
from data.data_loader import load_all_data
from algorithms.dfs_backtracking import solve, validate_schedule

from validation.csv_validator import (
    EXPECTED_HEADERS,
    validate_headers,
    validate_unique_keys,
    validate_foreign_keys,
    validate_allowed_values,
    validate_course_cohort_years
)


print("=" * 45)
print("       UNIVERSITY SESSION SCHEDULER")
print("=" * 45)


# Step 1: Validate CSV files
print("\n[1] Validating CSV files...")

for filename in EXPECTED_HEADERS:
    validate_headers(filename)
    validate_unique_keys(filename)
    validate_foreign_keys(filename)
    validate_allowed_values(filename)

year_errors = validate_course_cohort_years()

if year_errors:
    for error in year_errors:
        print("  -", error)

    raise SystemExit("\nCSV validation failed.")

print("  [OK] All CSV files are valid.")


# Step 2: Load project data
print("\n[2] Loading project data...")

data = load_all_data()

sessions = data["sessions"]
teachers = data["teachers"]
rooms = data["rooms"]

print(f"  Sessions: {len(sessions)}")
print(f"  Teachers: {len(teachers)}")
print(f"  Rooms: {len(rooms)}")


# Step 3: Run DFS
print("\n[3] Starting DFS scheduling...")

result = solve(sessions, teachers, rooms)


if result["status"] == "SUCCESS":
    errors = validate_schedule(
        sessions,
        teachers,
        rooms,
        result["placements"]
    )

    if errors:
        print("\n  [FAILED] Schedule validation:")

        for error in errors:
            print("  -", error)

    else:
        print("  [OK] Schedule validation passed.")


# Step 4: Display result
print("\n" + "=" * 45)
print("              FINAL RESULT")
print("=" * 45)

if result["status"] == "SUCCESS":
    placements = result["placements"]

    print("Status: SUCCESS")
    print(f"Scheduled sessions: {len(placements)}")

    days = {
        "sun": "Sunday",
        "mon": "Monday",
        "tue": "Tuesday",
        "wed": "Wednesday",
        "thu": "Thursday"
    }

    print("\n--- FINAL SCHEDULE ---")

    for placement in placements.values():
        day = days.get(placement.day, placement.day)

        print(f"\nSession ID : {placement.session_id}")
        print(f"Day        : {day}")
        print(f"Start Time : {placement.start}")
        print(f"Room       : {placement.room_id}")
        print("-" * 30)

elif result["status"] == "NO_SOLUTION":
    print("Status: NO SOLUTION")
    print("No valid timetable could be generated.")

elif result["status"] == "TIMEOUT":
    print("Status: TIMEOUT")
    print("Scheduling exceeded the time limit.")

print("=" * 45)
