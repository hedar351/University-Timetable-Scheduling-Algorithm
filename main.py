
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

print("=" * 55)
print("             UNIVERSITY SESSION SCHEDULER")
print("=" * 55)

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

print("[OK] All CSV files are valid.")

print("\n[2] Loading project data...")

data = load_all_data()

sessions = data["sessions"]
teachers = data["teachers"]
rooms = data["rooms"]
courses = data["courses"]
groups = data["groups"]
cohorts = data["cohorts"]

print(f"Sessions : {len(sessions)}")
print(f"Teachers : {len(teachers)}")
print(f"Rooms    : {len(rooms)}")
print(f"Courses  : {len(courses)}")

print("\n[3] Starting DFS scheduling...")

result = solve(sessions, teachers, rooms)

schedule_valid = False

if result["status"] == "SUCCESS":

    errors = validate_schedule(
        sessions,
        teachers,
        rooms,
        result["placements"]
    )

    if errors:
        print("\n[FAILED] Schedule validation:")

        for error in errors:
            print("  -", error)

    else:
        schedule_valid = True
        print("[OK] Schedule validation passed.")


print("\n" + "=" * 55)
print("              FINAL UNIVERSITY SCHEDULE")
print("=" * 55)


if result["status"] == "SUCCESS" and schedule_valid:

    placements = result["placements"]

    course_map = {course.id: course for course in courses}
    teacher_map = {teacher.id: teacher for teacher in teachers}
    room_map = {room.id: room for room in rooms}
    session_map = {session.id: session for session in sessions}
    group_map = {group.id: group for group in groups}
    cohort_map = {cohort.id: cohort for cohort in cohorts}

    days = {
        "sun": "Sunday",
        "mon": "Monday",
        "tue": "Tuesday",
        "wed": "Wednesday",
        "thu": "Thursday"
    }

    for placement in placements.values():

        session = session_map[placement.session_id]

        course = course_map.get(session.course_id)
        teacher = teacher_map.get(session.teacher_id)
        room = room_map.get(placement.room_id)

        course_name = course.name if course else "Unknown Course"
        teacher_name = teacher.name if teacher else "Unknown Teacher"
        room_name = room.name if room else "Unknown Room"

        day = days.get(placement.day, placement.day)

        start_hour, start_minute = map(int, placement.start.split(":"))

        start_minutes = start_hour * 60 + start_minute
        end_minutes = start_minutes + session.duration * 60

        end_hour = end_minutes // 60
        end_minute = end_minutes % 60

        end_time = f"{end_hour:02d}:{end_minute:02d}"

        student_groups = set()

        for group_id in session.group_ids:

            group = group_map.get(group_id)

            if group:
                cohort = cohort_map.get(group.cohort_id)

                if cohort:
                    student_groups.add(
                        f"Year {cohort.year} - {cohort.major}"
                    )

        students = ", ".join(sorted(student_groups))

        if not students:
            students = "Not specified"

        print(f"\nCourse       : {course_name}")
        print(f"Teacher      : {teacher_name}")
        print(f"Type         : {session.type}")
        print(f"Students     : {students}")
        print(f"Day          : {day}")
        print(f"Time         : {placement.start} - {end_time}")
        print(f"Room         : {room_name}")

        print("-" * 55)

    print("\nTotal Scheduled Sessions:", len(placements))
    print("Schedule Validation: PASSED")


elif result["status"] == "SUCCESS":

    print("Status: SCHEDULE VALIDATION FAILED")
    print("The generated schedule contains validation errors.")


elif result["status"] == "NO_SOLUTION":

    print("Status: NO SOLUTION")
    print("No valid timetable could be generated.")


elif result["status"] == "TIMEOUT":

    print("Status: TIMEOUT")
    print("Scheduling exceeded the time limit.")


print("=" * 55)
