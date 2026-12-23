from dataclasses import dataclass, field


@dataclass
class Cohort:
    id: str
    year: int
    major: str


@dataclass
class Group:
    id: str
    cohort_id: str


@dataclass
class Course:
    id: str
    name: str
    cohort_ids: list[str] = field(default_factory=list)
    
    
    
@dataclass
class Teacher:
    id: str
    name: str
    availability: list[dict] = field(default_factory=list)

# قائمة؟  availability ليش
# لأن المدرس أو المكان ممكن يكون عنده عدة فترات توفر بأيام مختلفة.

@dataclass
class Room:
    id: str
    name: str
    type: str
    availability: list[dict] = field(default_factory=list)  
    
@dataclass
class Session:
    id: str
    course_id: str
    type: str
    teacher_id: str
    duration: int
    group_ids: list[str] = field(default_factory=list)


@dataclass
class Placement:
    session_id: str
    day: str
    start: str
    room_id: str
    
    
#  dataclass استخدمنا 
#  تلقائيا init  لانها بتولد تابع   
#  بالتالي ما منضطر نكتب تابع إنشاء كل كلاس يدوياً
#   وتسهّل إنشاء الكائنات 
# :مثلا 
# cohort = Cohort("4-AI", 4, "AI")
#  :بايثون يتنشئ الكائن و بتسند القيم تلقائيا
# - cohort.id = "4-AI"
# - cohort.year = 4
# - cohort.major = "AI"