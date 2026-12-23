import csv
from pathlib import Path
from data.csv_reader import load_csv
EXPECTED_HEADERS = {
    "cohorts.csv": [
        "cohort_id", "year", "specialization"
    ],
    "groups.csv": [
        "group_id", "cohort_id"
    ],
    "courses.csv": [
        "course_id", "name"
    ],
    "course_cohorts.csv": [
        "course_id", "cohort_id"
    ],
    "teachers.csv": [
        "teacher_id", "name"
    ],
    "rooms.csv": [
        "room_id", "name", "type"
    ],
    "teacher_availability.csv": [
        "teacher_id", "day", "start", "end"
    ],
    "room_availability.csv": [
        "room_id", "day", "start", "end"
    ],
    "teacher_preferences.csv": [
        "teacher_id", "prefer_period", "prefer_days"
    ],
    "sessions.csv": [
        "session_id", "course_id", "type",
        "teacher_id", "duration"
    ],
    "session_groups.csv": [
        "session_id", "group_id"
    ]
}





PRIMARY_KEYS = {
    "cohorts.csv": ["cohort_id"],
    "groups.csv": ["group_id"],
    "courses.csv": ["course_id"],
    "course_cohorts.csv": ["course_id", "cohort_id"],
    "teachers.csv": ["teacher_id"],
    "rooms.csv": ["room_id"],
    "teacher_availability.csv": [
        "teacher_id", "day", "start", "end"
    ],
    "room_availability.csv": [
        "room_id", "day", "start", "end"
    ],
    "teacher_preferences.csv": ["teacher_id"],
    "sessions.csv": ["session_id"],
    "session_groups.csv": ["session_id", "group_id"]
}


def validate_unique_keys(filename: str) -> bool:
    rows = load_csv(filename)
    key_columns = PRIMARY_KEYS[filename]

    seen = set()

    for row in rows:
        key = tuple(row[column] for column in key_columns)

        if key in seen:
            raise ValueError(
                f"Duplicate key in {filename}: {key}"
            )

        seen.add(key)

    return True


def validate_headers(filename: str) -> bool:
    project_dir = Path(__file__).resolve().parent.parent
    file_path = project_dir / "csv_data" / filename

    with file_path.open(
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        reader = csv.reader(file)
        actual_headers = next(reader, None)

    if actual_headers is None:
        raise ValueError(f"CSV file is empty: {filename}")

    expected = EXPECTED_HEADERS[filename]

    missing = set(expected) - set(actual_headers)
    unexpected = set(actual_headers) - set(expected)

    if missing or unexpected:
        raise ValueError(
            f"Invalid headers in {filename}. "
            f"Missing: {missing}. Unexpected: {unexpected}"
        )

    if len(actual_headers) != len(set(actual_headers)):
        raise ValueError(f"Duplicate headers in {filename}")

    return True


FOREIGN_KEYS = {
    "groups.csv": [
        ("cohort_id", "cohorts.csv", "cohort_id")
    ],
    "course_cohorts.csv": [
        ("course_id", "courses.csv", "course_id"),
        ("cohort_id", "cohorts.csv", "cohort_id")
    ],
    "sessions.csv": [
        ("course_id", "courses.csv", "course_id"),
        ("teacher_id", "teachers.csv", "teacher_id")
    ],
    "session_groups.csv": [
        ("session_id", "sessions.csv", "session_id"),
        ("group_id", "groups.csv", "group_id")
    ],
    "teacher_availability.csv": [
        ("teacher_id", "teachers.csv", "teacher_id")
    ],
    "room_availability.csv": [
        ("room_id", "rooms.csv", "room_id")
    ],
    "teacher_preferences.csv": [
        ("teacher_id", "teachers.csv", "teacher_id")
    ]
}


def validate_foreign_keys(filename: str) -> bool:
    rows = load_csv(filename)

    for column, target_file, target_column in FOREIGN_KEYS.get(filename, []):

        target_rows = load_csv(target_file)

        valid_ids = {
            row[target_column] for row in target_rows
        }

        for row in rows:
            value = row[column]

            if value not in valid_ids:
                raise ValueError(
                    f"Invalid reference in {filename}: "
                    f"{column}={value} "
                    f"does not exist in {target_file}"
                )

    return True


ALLOWED_VALUES = {
    "cohorts.csv": {
        "year": {"4", "5"}
    },
    "sessions.csv": {
        "duration": {"2", "3"}
    }
}


def validate_allowed_values(filename: str) -> bool:
    rows = load_csv(filename)

    allowed_columns = ALLOWED_VALUES.get(filename, {})

    for row_number, row in enumerate(rows, start=2):
        for column, allowed_values in allowed_columns.items():

            value = row[column]

            if value not in allowed_values:
                raise ValueError(
                    f"Invalid value in {filename}, "
                    f"row {row_number}: "
                    f"{column}={value}. "
                    f"Allowed values: {allowed_values}"
                )

    return True

def validate_course_cohort_years() -> list[str]:
    cohorts = load_csv("cohorts.csv")
    course_cohorts = load_csv("course_cohorts.csv")

    return check_course_years(cohorts, course_cohorts)

def check_course_years(cohorts, course_cohorts) -> list[str]:
    cohort_years = {
        row["cohort_id"]: row["year"]
        for row in cohorts
    }

    course_years = {}

    for row in course_cohorts:
        course_id = row["course_id"]
        cohort_id = row["cohort_id"]

        year = cohort_years[cohort_id]

        if course_id not in course_years:
            course_years[course_id] = set()

        course_years[course_id].add(year)

    errors = []

    for course_id, years in course_years.items():
        if len(years) > 1:
            errors.append(
                f"Course {course_id} is linked to multiple years: "
                f"{sorted(years)}"
            )

    return errors