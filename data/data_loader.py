from data.csv_reader import load_csv
from models.entities import Cohort, Group, Course, Teacher, Room, Session


def load_cohorts() -> list[Cohort]:
    rows = load_csv("cohorts.csv")

    cohorts = []

    for row in rows:
        cohort = Cohort(
            id=row["cohort_id"],
            year=int(row["year"]),
            major=row["specialization"]
        )

        cohorts.append(cohort)

    return cohorts


def load_groups() -> list[Group]:
    rows = load_csv("groups.csv")

    groups = []

    for row in rows:
        group = Group(
            id=row["group_id"],
            cohort_id=row["cohort_id"]
        )

        groups.append(group)

    return groups

def load_courses() -> list[Course]:
    course_rows = load_csv("courses.csv") #المقررات
    relation_rows = load_csv("course_cohorts.csv") #علاقات المقررات بالدفعات

    courses = []

    for row in course_rows:
        course = Course(
            id=row["course_id"],
            name=row["name"]
        )

        for relation in relation_rows:
            if relation["course_id"] == course.id:
                course.cohort_ids.append(
                    relation["cohort_id"]
                )

        courses.append(course)

    return courses


def load_teachers() -> list[Teacher]:
    teacher_rows = load_csv("teachers.csv")
    availability_rows = load_csv("teacher_availability.csv")

    teachers = []
 # نربط كل مدرس بفترات توفره
    for row in teacher_rows:
        teacher = Teacher(
            id=row["teacher_id"],
            name=row["name"]
        )

        for availability in availability_rows:
            if availability["teacher_id"] == teacher.id:
                teacher.availability.append({
                    "day": availability["day"],
                    "start": availability["start"],
                    "end": availability["end"]
                })

        teachers.append(teacher)

    return teachers



def load_rooms() -> list[Room]:
    room_rows = load_csv("rooms.csv")
    availability_rows = load_csv("room_availability.csv")

    rooms = []

    for row in room_rows:
        room = Room(
            id=row["room_id"],
            name=row["name"],
            type=row["type"]
        )

        for availability in availability_rows:
            if availability["room_id"] == room.id:
                room.availability.append({
                    "day": availability["day"],
                    "start": availability["start"],
                    "end": availability["end"]
                })

        rooms.append(room)

    return rooms


def load_sessions() -> list[Session]:
    session_rows = load_csv("sessions.csv")#يحتوي معلومات الجلسات
    relation_rows = load_csv("session_groups.csv")#يحدد الفئات التي تحضر كل جلسة

    sessions = []

    for row in session_rows:
        session = Session(
            id=row["session_id"],
            course_id=row["course_id"],
            type=row["type"],
            teacher_id=row["teacher_id"],
            duration=int(row["duration"])
        )
# ربط الجلسة بالفئات
        for relation in relation_rows:
            if relation["session_id"] == session.id:
                session.group_ids.append(
                    relation["group_id"]
                )

        sessions.append(session)

    return sessions

def load_all_data() -> dict:
    data = {
        "cohorts": load_cohorts(),
        "groups": load_groups(),
        "courses": load_courses(),
        "teachers": load_teachers(),
        "rooms": load_rooms(),
        "sessions": load_sessions()
    }

    return data


# مسؤولية
# load_csv قراءة الملفات باستخدام تابع  
# انشاء الكائنات
# ربط المقررات بالتخصصات
# ربط الجلسات بالفئات
# ربط المدرسين والأماكن بفترات التوفر