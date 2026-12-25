# فحوصات التعارض

from models.entities import Placement
import time

DAYS = ["sun", "mon", "tue", "wed", "thu"]
#   بخوارزمية البحث لان رح يتم استدعاء الباقي بشكل تلقائي is_valid_placement  رح نستدعي تابع  
#  رح نستدعيها  بخوارزمية البحث لأنها بتعطينا الخيارات الممكنة لكل جلسة generate_domain وال
def time_to_minutes(time_str: str) -> int:
    # تستقبل الوقت كنص وترجع عدد الدقائق كعدد صحيح
    hours, minutes = map(int, time_str.split(":"))
    return hours * 60 + minutes

def minutes_to_time(total_minutes: int) -> str:
    # هون منرجع الوقت كنص من عدد الدقائق
    hours = total_minutes // 60
    minutes = total_minutes % 60

    return f"{hours}:{minutes:02d}"

def generate_start_times(duration: int) -> list[str]:
    
    #17:30 هل تابع بيستقبل مدة الجلسة وترجع اوقات البداية يلي بتخلص قبل او عند الساعة 
    # :يعني
    # تفحص هل الجلسة إذا بدأت بوقت معين بتخلص قبل نهاية الدوام
    
    start_times = []

    day_start = time_to_minutes("8:30")
    day_end = time_to_minutes("17:30")

    current = day_start

    while current + duration * 60 <= day_end:
        start_times.append(minutes_to_time(current))
        current += 60

    return start_times

def get_compatible_rooms(session, rooms):
    # نعرض الاماكن المناسبة حسب نوع الجلسة من دون الاهتمام للحجز
    if session.type == "theory":#اذا كانت الجلسة نظرية مناخد مدرج
        required_type = "hall"
    elif session.type == "lab":#اذا كانت الجلسة مختبر مناخد مختبر
        required_type = "lab"
    else:
        raise ValueError(f"Unknown session type: {session.type}")

    return [
        room for room in rooms
        if room.type == required_type
    ]
    
    
def is_teacher_available(teacher, day, start, duration):
    # هون منرجع اذا المعلم متاح في اليوم والوقت المحدد
    if not teacher.availability:#عم نفحص فقط إذا حاطين اوقات توفر للمعلم اذا ما كنا حاطين اوقات منخليه متوفر طول الوقت 
        return True

    session_start = time_to_minutes(start)
    session_end = session_start + duration * 60

    for period in teacher.availability:
        if period["day"] != day:
            continue

        available_start = time_to_minutes(period["start"])
        available_end = time_to_minutes(period["end"])

        if (
            available_start <= session_start
            and session_end <= available_end
        ):
            return True

    return False


def is_room_available(room, day, start, duration):
    # هون منرجع اذا المكان متاحة في اليوم والوقت المحدد
    if not room.availability:
        return True

    session_start = time_to_minutes(start)
    session_end = session_start + duration * 60

    for period in room.availability:
        if period["day"] != day:
            continue

        available_start = time_to_minutes(period["start"])
        available_end = time_to_minutes(period["end"])

        if (
            available_start <= session_start
            and session_end <= available_end
        ):
            return True

    return False


def generate_domain(session, teachers, rooms):
    # بساعدنا نعرف وين وايمتا منحط المحاضرات حسب توفر المعلم ونوع المحاضرة برجع عدة خيارات
 
    teacher = next(#رجّع أول مدرّس تحقق فيه الشرط
        teacher for teacher in teachers
        if teacher.id == session.teacher_id
    )

    compatible_rooms = get_compatible_rooms(session, rooms)

    domain = []

    for day in DAYS:
        #  يختار يوم
        #   يجرب وقت بداية
        #  يجرب مكان
        #   يفحص التوفر
        for start in generate_start_times(session.duration):
            if not is_teacher_available(
                teacher, day, start, session.duration
            ):
                continue

            for room in compatible_rooms:
                if not is_room_available(
                    room, day, start, session.duration
                ):
                    continue

                placement = Placement(
                    session_id=session.id,
                    day=day,
                    start=start,
                    room_id=room.id
                )

                domain.append(placement)

    return domain


def time_overlap(start1, duration1, start2, duration2):
  #هون منرجع اذا في تداخل بين وقتين
    start1_minutes = time_to_minutes(start1)
    start2_minutes = time_to_minutes(start2)

    end1_minutes = start1_minutes + duration1 * 60
    end2_minutes = start2_minutes + duration2 * 60

    return (
        start1_minutes < end2_minutes
        and start2_minutes < end1_minutes
    )
def teacher_conflict(session1, placement1, session2, placement2):
    # هون منرجع اذا كان هناك تداخل بين محاضرات نفس المعلم
    if session1.teacher_id != session2.teacher_id:
        return False

    if placement1.day != placement2.day:
        return False

    return time_overlap(
        placement1.start,
        session1.duration,
        placement2.start,
        session2.duration
    )    
    
def room_conflict(session1, placement1, session2, placement2):
    # هون منرجع اذا كان هناك تداخل بين محاضرات نفس المكان
    if placement1.room_id != placement2.room_id:
        return False

    if placement1.day != placement2.day:
        return False

    return time_overlap(
        placement1.start,
        session1.duration,
        placement2.start,
        session2.duration
    )
    
    
def group_conflict(session1, placement1, session2, placement2):
 
    shared_groups = set(session1.group_ids) & set(session2.group_ids)
# اذا ما في فئات مشتركة بين الجلسات، ما في تداخل
    if not shared_groups:
        return False

    if placement1.day != placement2.day:
        return False

    return time_overlap(
        placement1.start,
        session1.duration,
        placement2.start,
        session2.duration
    )
    
    
def has_conflict(session1, placement1, session2, placement2):
    # تستقبل جلستين اذا في تداخل بين الجلسات حسب المعلم، المكان، والفئات المشتركة
    return (
        teacher_conflict(session1, placement1, session2, placement2)
        or room_conflict(session1, placement1, session2, placement2)
        or group_conflict(session1, placement1, session2, placement2)
    )#  يعني في تعارض true 
    
def is_valid_placement(session, placement, placements, sessions):
    #هون منرجع اذا الجلسة يلي بدنا نحطها في المكان والوقت المحدد ما بتتعارض مع الجلسات يلي موجودة مسبقاً
    sessions_by_id = {
        s.id: s for s in sessions
    }

    for placed_session_id, placed_placement in placements.items():
        placed_session = sessions_by_id[placed_session_id]

        if has_conflict(
            session,
            placement,
            placed_session,
            placed_placement
        ):
            return False

    return True

# هذا التابع بيرجع الخيارات الصالحة للجلسة الحالية
# بياخد الخيارات الأصلية من Domain وبيفحص كل خيار
# باستخدام is_valid_placement ليتأكد أنه ما بيتعارض مع الجلسات المجدولة مسبقاً
# يعني ما بيولد خيارات جديدة، فقط بيستبعد الخيارات غير الصالحة
def get_valid_placements(session, domains, placements, sessions):
    valid_placements = []

    for placement in domains[session.id]:
        if is_valid_placement(
            session, placement, placements, sessions
        ):
            valid_placements.append(placement)

    return valid_placements

# هذا التابع بيحسب Degree لكل جلسة
# يعني بيحسب عدد الجلسات الأخرى غير المجدولة يلي ممكن تتعارض معها
# من خلال المدرس المشترك أو المجموعات المشتركة أو نوع الغرفة
# كل جلسة ثانية بتنحسب مرة واحدة حتى لو في أكثر من سبب للتعارض
# منستخدمه لما يكون في تعادل بين الجلسات حسب MRV
def calculate_degree(session, unassigned_sessions):
    degree = 0

    for other in unassigned_sessions:
        if other.id == session.id:
            continue

        same_teacher = session.teacher_id == other.teacher_id

        shared_groups = bool(
            set(session.group_ids) & set(other.group_ids)
        )

        same_room_type = session.type == other.type

        if same_teacher or shared_groups or same_room_type:
            degree += 1

    return degree

# هذا التابع بيختار الجلسة التالية يلي لازم نعملها Schedule
# أول شي بيحسب عدد الخيارات الصالحة لكل جلسة غير مجدولة باستخدام MRV
# بيختار الجلسة يلي عندها أقل عدد من الخيارات
# إذا صار تعادل، بيستخدم Degree وبيختار الجلسة يلي عندها Degree أعلى
# إذا ما في أي خيار صالح لإحدى الجلسات، بيرجع None حتى نعمل Backtracking
# كمان بيرجع الخيارات الصالحة للجلسة المختارة حتى ما نعيد حسابها
def select_next_session(sessions, domains, placements):
    best_session = None
    best_valid_placements = None

    best_count = float("inf")
    best_degree = -1

    for session in sessions:
        if session.id in placements:
            continue

        valid = get_valid_placements(
            session, domains, placements, sessions
        )

        if len(valid) == 0:
            return None, []

        degree = calculate_degree(
            session,
            [
                s for s in sessions
                if s.id not in placements
            ]
        )

        if len(valid) < best_count:
            best_session = session
            best_valid_placements = valid
            best_count = len(valid)
            best_degree = degree

        elif len(valid) == best_count and degree > best_degree:
            best_session = session
            best_valid_placements = valid
            best_degree = degree

    return best_session, best_valid_placements


# هذا هو التابع الأساسي لخوارزمية DFS مع Backtracking
# بيستقبل الجلسات والخيارات الممكنة والجدول الحالي
# إذا كل الجلسات صارت مجدولة، بيرجع True لأننا وصلنا للحل
# بيستخدم select_next_session لاختيار الجلسة التالية حسب MRV و Degree
# بيجرب كل Placement صالح للجلسة المختارة
# إذا نجح المسار الحالي، بيرجع True
# إذا فشل، بيحذف آخر Placement أضافه وبيجرب الخيار التالي
# إذا استنفد كل الخيارات بدون حل، بيرجع False
# deadline بيحدد الوقت النهائي المسموح للبحث، وإذا انتهى بيرفع TimeoutError
def dfs(sessions, domains, placements, deadline=None):
    if len(placements) == len(sessions):
        return True

    if deadline is not None and time.perf_counter() >= deadline:
        raise TimeoutError

    session, valid_placements = select_next_session(
        sessions, domains, placements
    )

    if session is None:
        return False

    for placement in valid_placements:
        placements[session.id] = placement

        if dfs(sessions, domains, placements, deadline):
            return True

        del placements[session.id]

    return False

# هذا التابع هو نقطة البداية لتشغيل خوارزمية DFS
# بيستقبل الجلسات والمدرسين والغرف مع الوقت الأقصى للبحث
# أولاً بيولد Domain لكل جلسة باستخدام generate_domain
# إذا جلسة ما عندها أي خيارات ممكنة، بيرجع NO_SOLUTION
# بعد تجهيز جميع Domains، بيبدأ DFS باستخدام جدول فارغ
# إذا وجد جدول صالح، بيرجع SUCCESS مع جميع Placements
# إذا استنفد البحث بدون حل، بيرجع NO_SOLUTION
# وإذا انتهى الوقت المسموح، بيرجع TIMEOUT
def solve(sessions, teachers, rooms, timeout_seconds=60):
    deadline = time.perf_counter() + timeout_seconds

    domains = {}

    try:
        for session in sessions:
            if time.perf_counter() >= deadline:
                raise TimeoutError

            domains[session.id] = generate_domain(
                session, teachers, rooms
            )

            if not domains[session.id]:
                return {
                    "status": "NO_SOLUTION",
                    "placements": {}
                }

        placements = {}

        if dfs(sessions, domains, placements, deadline):
            return {
                "status": "SUCCESS",
                "placements": placements
            }

        return {
            "status": "NO_SOLUTION",
            "placements": {}
        }

    except TimeoutError:
        return {
            "status": "TIMEOUT",
            "placements": {}
        }


# هذا التابع بيفحص الجدول النهائي بعد انتهاء خوارزمية البحث
# بيتأكد أن كل الجلسات موجودة وما في جلسات غير معروفة
# بيتأكد أن المدرسين والغرف موجودين ومتاحين بالوقت المحدد
# بيتأكد أن نوع الغرفة مناسب لنوع الجلسة
# بعدين بيفحص كل زوج من الجلسات حتى يكتشف أي تعارض بينها
# بيرجع قائمة بالأخطاء، وإذا كانت فارغة فهذا يعني أن الجدول اجتاز الفحص
def validate_schedule(sessions, teachers, rooms, placements):
    errors = []

    sessions_by_id = {s.id: s for s in sessions}
    teachers_by_id = {t.id: t for t in teachers}
    rooms_by_id = {r.id: r for r in rooms}

    # Check missing and unknown sessions
    expected_ids = set(sessions_by_id)
    scheduled_ids = set(placements)

    for session_id in expected_ids - scheduled_ids:
        errors.append(f"Missing session: {session_id}")

    for session_id in scheduled_ids - expected_ids:
        errors.append(f"Unknown session: {session_id}")

    # Check each placement
    for session_id, placement in placements.items():
        session = sessions_by_id.get(session_id)

        if session is None:
            continue

        if placement.session_id != session_id:
            errors.append(f"Incorrect placement ID: {session_id}")

        teacher = teachers_by_id.get(session.teacher_id)

        if teacher is None:
            errors.append(f"Unknown teacher: {session.teacher_id}")
        elif not is_teacher_available(
            teacher, placement.day, placement.start, session.duration
        ):
            errors.append(f"Teacher unavailable: {session_id}")

        room = rooms_by_id.get(placement.room_id)

        if room is None:
            errors.append(f"Unknown room: {placement.room_id}")
        else:
            compatible_ids = {
                r.id for r in get_compatible_rooms(session, rooms)
            }

            if room.id not in compatible_ids:
                errors.append(f"Incompatible room: {session_id}")

            if not is_room_available(
                room, placement.day, placement.start, session.duration
            ):
                errors.append(f"Room unavailable: {session_id}")

    # Check conflicts between every pair of scheduled sessions
    scheduled = [
        (sessions_by_id[sid], placement)
        for sid, placement in placements.items()
        if sid in sessions_by_id
    ]

    for i in range(len(scheduled)):
        session1, placement1 = scheduled[i]

        for j in range(i + 1, len(scheduled)):
            session2, placement2 = scheduled[j]

            if has_conflict(
                session1, placement1,
                session2, placement2
            ):
                errors.append(
                    f"Conflict: {session1.id} and {session2.id}"
                )

    return errors