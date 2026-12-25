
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


# Step 1: Validate CSV files
print("Validating CSV files...")

for filename in EXPECTED_HEADERS:
    validate_headers(filename)
    validate_unique_keys(filename)
    validate_foreign_keys(filename)
    validate_allowed_values(filename)

year_errors = validate_course_cohort_years()

if year_errors:
    for error in year_errors:
        print(error)

    raise SystemExit("CSV validation failed.")

print("CSV validation passed.")


# Step 2: Load project data
print("\nLoading project data...")

data = load_all_data()

sessions = data["sessions"]
teachers = data["teachers"]
rooms = data["rooms"]

print("Sessions:", len(sessions))
print("Teachers:", len(teachers))
print("Rooms:", len(rooms))


# Step 3: Run DFS
print("\nStarting DFS...")

result = solve(sessions, teachers, rooms)

if result["status"] == "SUCCESS":
    errors = validate_schedule(
        sessions,
        teachers,
        rooms,
        result["placements"]
    )

    if errors:
        print("\nSchedule validation FAILED:")

        for error in errors:
            print(error)

    else:
        print("\nSchedule validation PASSED!")


# Step 4: Display result
print("\n--- SCHEDULING RESULT ---")
print("Status:", result["status"])

if result["status"] == "SUCCESS":
    placements = result["placements"]

    print("Scheduled sessions:", len(placements))

    for placement in placements.values():
        print(placement)

elif result["status"] == "NO_SOLUTION":
    print("No valid timetable found.")

elif result["status"] == "TIMEOUT":
    print("Scheduling exceeded the time limit.")
