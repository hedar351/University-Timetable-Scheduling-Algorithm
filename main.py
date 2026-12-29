from data.data_loader import load_all_data
from algorithms.dfs_backtracking import solve, validate_schedule
from validation.csv_validator import (
    EXPECTED_HEADERS,
    validate_headers,
    validate_unique_keys,
    validate_foreign_keys,
    validate_allowed_values,
    validate_course_cohort_years,
)


DAYS = {
    "sun": "Sunday",
    "mon": "Monday",
    "tue": "Tuesday",
    "wed": "Wednesday",
    "thu": "Thursday",
}


def time_to_minutes(time_str: str) -> int:
    hours, minutes = map(int, time_str.split(":"))
    return hours * 60 + minutes


def minutes_to_time(total_minutes: int) -> str:
    hours = total_minutes // 60
    minutes = total_minutes % 60
    return f"{hours:02d}:{minutes:02d}"


def display_schedule(data, placements):
    """Print the schedule grouped by year and major, then by day."""
    sessions_by_id = {session.id: session for session in data["sessions"]}
    courses_by_id = {course.id: course for course in data["courses"]}
    teachers_by_id = {teacher.id: teacher for teacher in data["teachers"]}
    rooms_by_id = {room.id: room for room in data["rooms"]}
    groups_by_id = {group.id: group for group in data["groups"]}
    cohorts_by_id = {cohort.id: cohort for cohort in data["cohorts"]}

    major_names = {
        "AI": "Artificial Intelligence",
        "SE": "Software Engineering",
        "NET": "Network Engineering",
    }
    major_order = ["AI", "SE", "NET"]
    day_order = {day_code: index for index, day_code in enumerate(DAYS)}

    rows = []

    for session_id, placement in placements.items():
        session = sessions_by_id[session_id]
        course = courses_by_id[session.course_id]
        teacher = teachers_by_id[session.teacher_id]
        room = rooms_by_id[placement.room_id]

        start_minutes = time_to_minutes(placement.start)
        end_time = minutes_to_time(start_minutes + session.duration * 60)

        group_labels = []
        cohort_keys = set()

        for group_id in session.group_ids:
            group = groups_by_id[group_id]
            cohort = cohorts_by_id[group.cohort_id]
            cohort_keys.add((cohort.major, cohort.year))
            group_labels.append(
                f"{group.id} ({major_names.get(cohort.major, cohort.major)} - Year {cohort.year})"
            )

        rows.append({
            "day_code": placement.day,
            "day_name": DAYS.get(placement.day, placement.day),
            "start_minutes": start_minutes,
            "start": minutes_to_time(start_minutes),
            "end": end_time,
            "course": course.name,
            "type": session.type,
            "teacher": teacher.name,
            "groups": ", ".join(group_labels) if group_labels else "—",
            "room": room.name,
            "session_id": session.id,
            "cohort_keys": cohort_keys,
        })

    print("\\n" + "=" * 88)
    print("Final Weekly Schedule by Year and Major")
    print("=" * 88)

    total_sessions = len(rows)

    for year in (4, 5):
        year_level_rows = [row for row in rows if any(key[1] == year for key in row["cohort_keys"])]
        if not year_level_rows:
            continue

        print("\\n" + "#" * 88)
        print(f"Year: {year}")
        print("#" * 88)

        for major in major_order:
            year_rows = [
                row for row in year_level_rows
                if (major, year) in row["cohort_keys"]
            ]
            if not year_rows:
                continue

            print("\\n" + "-" * 88)
            print(f"Major: {major_names[major]}")
            print("-" * 88)

            year_rows.sort(key=lambda row: (
                day_order.get(row["day_code"], len(day_order)),
                row["start_minutes"],
                row["course"].casefold(),
            ))

            current_day = None
            for row in year_rows:
                if row["day_code"] != current_day:
                    current_day = row["day_code"]
                    print("\\n" + "." * 88)
                    print(row["day_name"])
                    print("." * 88)

                session_type = {
                    "theory": "Theory",
                    "lab": "Lab",
                }.get(row["type"], row["type"])

                print(f"\\n  Course       : {row['course']}")
                print(f"  Time         : {row['start']} - {row['end']}")
                print(f"  Type         : {session_type}")
                print(f"  Teacher      : {row['teacher']}")
                print(f"  Group(s)     : {row['groups']}")
                print(f"  Room         : {row['room']}")
                print(f"  Session ID   : {row['session_id']}")

    print("\\n" + "=" * 88)
    print(f"Total scheduled sessions (shared sessions counted once): {total_sessions}")
    print("=" * 88)


def main():
    print("=" * 60)
    print("             University Timetable Generator")
    print("=" * 60)

    # Step 1: Validate CSV files
    print("\n[1] Validating CSV files...")

    for filename in EXPECTED_HEADERS:
        validate_headers(filename)
        validate_unique_keys(filename)
        validate_foreign_keys(filename)
        validate_allowed_values(filename)

    year_errors = validate_course_cohort_years()
    if year_errors:
        print("\n[FAILED] There are errors in the course-year links:")
        for error in year_errors:
            print(f"  - {error}")
        raise SystemExit("\nExecution stopped due to data errors.")

    print("  [OK] All CSV files passed validation.")

    # Step 2: Load project data
    print("\n[2] Loading project data...")
    data = load_all_data()

    sessions = data["sessions"]
    teachers = data["teachers"]
    rooms = data["rooms"]

    print(f"  Sessions     : {len(sessions)}")
    print(f"  Teachers     : {len(teachers)}")
    print(f"  Rooms        : {len(rooms)}")

    # Step 3: Run DFS
    print("\n[3] Searching for a schedule that satisfies the hard constraints...")
    result = solve(sessions, teachers, rooms)

    # Step 4: Validate and display result
    print("\n" + "=" * 60)
    print("                     Search Result")
    print("=" * 60)

    if result["status"] == "SUCCESS":
        placements = result["placements"]
        print("Search status: A schedule was found.")
        print(f"Scheduled sessions: {len(placements)}")

        print("\n[4] Validating the resulting schedule...")
        errors = validate_schedule(sessions, teachers, rooms, placements)

        if errors:
            print("  [FAILED] The resulting schedule has problems:")
            for error in errors:
                print(f"  - {error}")
            print("\nThe schedule will not be shown as a valid schedule.")
            return

        print("  [OK] The schedule passed the constraint and conflict checks.")
        display_schedule(data, placements)

    elif result["status"] == "NO_SOLUTION":
        print("Search status: No solution was found.")
        print("No schedule satisfies all hard constraints with the current data.")

    elif result["status"] == "TIMEOUT":
        print("Search status: Timed out.")
        print("The search did not finish within the time limit.")

    else:
        print(f"Unknown status: {result['status']}")

    print("=" * 60)


if __name__ == "__main__":
    main()