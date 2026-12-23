# فحوصات التعارض

from models.entities import Placement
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