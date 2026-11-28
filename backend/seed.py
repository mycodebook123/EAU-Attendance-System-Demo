"""
Demo seed for the EAU Attendance Management System.

Fills every part of the app with realistic data so the dashboards,
charts, at-risk table, teacher monitoring, reports and notifications
all show something on a fresh deployment.

Dates are relative to the day you run it: the current semester always
started about 12 weeks ago, so the demo looks "live" whenever you re-seed.

Run:  python seed.py
WARNING: it deletes all existing data (except superusers) first.
"""
import os
import random
from datetime import date, datetime, time, timedelta
from decimal import ROUND_DOWN, Decimal
from zoneinfo import ZoneInfo

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sams.settings')
django.setup()

from django.contrib.auth.hashers import make_password  # noqa: E402
from django.db import transaction  # noqa: E402
from django.db.models.signals import post_save  # noqa: E402

from attendance.models import (  # noqa: E402
    AcademicYear, AttendanceRecord, Course, CourseOffering, Department,
    Enrollment, Notification, Programme, Section, Semester, Student,
    SystemSettings, TeachingSchedule, User, trigger_notifications,
)

random.seed(2026)          # same demo data every time
TZ = ZoneInfo('Africa/Addis_Ababa')
TODAY = date.today()
WEEKS = 12                 # weeks of classes already held this semester
SESSIONS_PER_WEEK = 2

# Seeding must never email or message anyone: switch off the absence
# signal, and let us set submitted_at / created_at ourselves.
post_save.disconnect(trigger_notifications, sender=AttendanceRecord)
AttendanceRecord._meta.get_field('submitted_at').auto_now_add = False
Notification._meta.get_field('created_at').auto_now_add = False


def aware(d, t):
    return datetime.combine(d, t, tzinfo=TZ)


# ─────────────────────────────────────────────────────────────
# Reference data
# ─────────────────────────────────────────────────────────────
PROGRAMMES = [
    # code, name, years, departments [(code, name)]
    ("AERO", "BSc Aeronautical Engineering", 5, [
        ("AERO-AP", "Aerodynamics & Propulsion"),
        ("AERO-SD", "Aircraft Structures & Design"),
    ]),
    ("MAINT", "BSc Aircraft Maintenance Engineering", 4, [
        ("MAINT-AP", "Airframe & Powerplant"),
        ("MAINT-AV", "Avionics"),
    ]),
    ("MGMT", "BSc Aviation Management & Operations", 4, [
        ("MGMT-OPS", "Airline & Airport Operations"),
        ("MGMT-BUS", "Aviation Business"),
    ]),
]

# code, name, year, semester, credit hours, department index (0/1)
COURSES = {
    "AERO": [
        ("AERO101", "Mathematics I", 1, 1, 48, 0),
        ("AERO102", "Physics I", 1, 1, 48, 0),
        ("AERO103", "Introduction to Aviation", 1, 1, 32, 1),
        ("AERO104", "Mathematics II", 1, 2, 48, 0),
        ("AERO105", "Physics II", 1, 2, 48, 0),
        ("AERO106", "Engineering Drawing", 1, 2, 40, 1),
        ("AERO201", "Aerodynamics I", 2, 1, 48, 0),
        ("AERO202", "Thermodynamics", 2, 1, 48, 0),
        ("AERO203", "Aircraft Structures I", 2, 1, 40, 1),
        ("AERO204", "Aerodynamics II", 2, 2, 48, 0),
        ("AERO205", "Aircraft Structures II", 2, 2, 40, 1),
        ("AERO301", "Flight Mechanics", 3, 1, 48, 0),
        ("AERO302", "Propulsion Systems", 3, 2, 48, 0),
        ("AERO303", "Aviation Safety", 3, 1, 32, 1),
        ("AERO401", "Flight Navigation", 4, 1, 40, 0),
        ("AERO402", "Aircraft Systems", 4, 2, 56, 1),
        ("AERO501", "Final Year Project", 5, 1, 64, 1),
    ],
    "MAINT": [
        ("MAINT101", "Engineering Mathematics", 1, 1, 48, 0),
        ("MAINT102", "Basic Electricity", 1, 1, 40, 1),
        ("MAINT103", "Technical English", 1, 1, 32, 0),
        ("MAINT104", "Aircraft Drawing", 1, 2, 32, 0),
        ("MAINT105", "Workshop Practice", 1, 2, 40, 0),
        ("MAINT201", "Aircraft Materials", 2, 1, 40, 0),
        ("MAINT202", "Airframe Maintenance", 2, 1, 48, 0),
        ("MAINT203", "Hydraulics & Pneumatics", 2, 2, 40, 0),
        ("MAINT204", "Human Factors in Maintenance", 2, 2, 32, 1),
        ("MAINT301", "Engine Maintenance", 3, 1, 48, 0),
        ("MAINT302", "Avionics Systems", 3, 2, 40, 1),
        ("MAINT401", "Aircraft Inspection", 4, 1, 48, 0),
        ("MAINT402", "Maintenance Management", 4, 2, 40, 0),
    ],
    "MGMT": [
        ("MGMT101", "Introduction to Management", 1, 1, 40, 1),
        ("MGMT102", "Aviation Economics", 1, 1, 40, 1),
        ("MGMT103", "Communication Skills", 1, 1, 32, 0),
        ("MGMT104", "Principles of Accounting", 1, 2, 40, 1),
        ("MGMT105", "Business Statistics", 1, 2, 40, 1),
        ("MGMT201", "Airport Operations", 2, 1, 40, 0),
        ("MGMT202", "Airline Management", 2, 1, 40, 0),
        ("MGMT203", "Air Cargo Management", 2, 2, 40, 0),
        ("MGMT204", "Marketing for Aviation", 2, 2, 32, 1),
        ("MGMT301", "Aviation Law", 3, 1, 32, 1),
        ("MGMT302", "Air Traffic Management", 3, 2, 40, 0),
        ("MGMT401", "Strategic Management", 4, 1, 40, 1),
        ("MGMT402", "Aviation Safety Management", 4, 2, 32, 0),
    ],
}

TEACHERS = [
    # username, first, last, programme code
    ("teacher1", "Mekdes", "Tadesse", "AERO"),
    ("teacher2", "Dawit", "Bekele", "AERO"),
    ("teacher3", "Tigist", "Haile", "AERO"),
    ("teacher4", "Samuel", "Tesfaye", "MAINT"),
    ("teacher5", "Liya", "Gebremedhin", "MAINT"),
    ("teacher6", "Yohannes", "Abera", "MGMT"),
    ("teacher7", "Hiwot", "Asfaw", "MGMT"),
    ("teacher8", "Ermias", "Getachew", "MGMT"),
]

FIRST_NAMES = [
    "Abebe", "Tigist", "Dawit", "Sara", "Yonas", "Kidist", "Bereket", "Marta",
    "Solomon", "Hanna", "Tewodros", "Selam", "Natnael", "Bethlehem", "Robel",
    "Abrham", "Meron", "Kaleb", "Eden", "Mikias", "Lidya", "Henok", "Rahel",
    "Fitsum", "Mahlet", "Yared", "Saron", "Biruk", "Azeb", "Daniel", "Ruth",
    "Nahom", "Feven", "Amanuel", "Hiwot", "Elias", "Sosina", "Kirubel",
    "Tsion", "Ephrem", "Helen", "Mulugeta", "Blen", "Samson", "Rediet",
]
LAST_NAMES = [
    "Girma", "Haile", "Bekele", "Tadesse", "Tesfaye", "Alemayehu", "Wolde",
    "Kebede", "Desta", "Mekonnen", "Alemu", "Tekle", "Hailu", "Yosef",
    "Mulugeta", "Assefa", "Negash", "Teshome", "Worku", "Getnet", "Tsegaye",
    "Abebe", "Gebre", "Lemma", "Fikru", "Ayele", "Shiferaw", "Demissie",
]

EXCUSE_REASONS = [
    "Medical appointment (note submitted)",
    "Sick leave, doctor's note provided",
    "Family emergency",
    "Representing EAU at an aviation workshop",
    "Approved leave by department",
    "Attending a funeral",
]

SLOT_PATTERNS = [  # two weekly slots per offering
    ((0, time(8, 30), time(10, 30)), (2, time(8, 30), time(10, 30))),    # Mon/Wed
    ((1, time(10, 45), time(12, 45)), (3, time(10, 45), time(12, 45))),  # Tue/Thu
    ((0, time(14, 0), time(16, 0)), (3, time(14, 0), time(16, 0))),      # Mon/Thu
    ((2, time(10, 45), time(12, 45)), (4, time(8, 30), time(10, 30))),   # Wed/Fri
    ((1, time(14, 0), time(16, 0)), (4, time(14, 0), time(16, 0))),      # Tue/Fri
]


@transaction.atomic
def run():
    # ─────────────────────────────────────────────────────────
    print("Clearing old data...")
    AttendanceRecord.objects.all().delete()
    TeachingSchedule.objects.all().delete()
    CourseOffering.objects.all().delete()
    Enrollment.objects.all().delete()
    Notification.objects.all().delete()
    Student.objects.all().delete()
    Section.objects.all().delete()
    Semester.objects.all().delete()
    AcademicYear.objects.all().delete()
    Course.objects.all().delete()
    User.objects.filter(is_superuser=False).exclude(username='admin').delete()
    Department.objects.all().delete()
    Programme.objects.all().delete()

    # ─────────────────────────────────────────────────────────
    print("Creating academic calendar...")
    this_monday = TODAY - timedelta(days=TODAY.weekday())
    sem_start = this_monday - timedelta(weeks=WEEKS)
    sem_end = sem_start + timedelta(weeks=16)
    sem_number = 2 if 2 <= sem_start.month <= 7 else 1
    ay_start_year = sem_start.year if sem_start.month >= 8 else sem_start.year - 1

    def ay_name(y):
        return f"{y}/{(y + 1) % 100:02d}"

    prev_ay = AcademicYear.objects.create(
        name=ay_name(ay_start_year - 1),
        start_date=date(ay_start_year - 1, 9, 1),
        end_date=date(ay_start_year, 8, 31),
        is_current=False,
    )
    Semester.objects.create(academic_year=prev_ay, number=1,
                            start_date=date(ay_start_year - 1, 9, 15),
                            end_date=date(ay_start_year, 1, 31))
    Semester.objects.create(academic_year=prev_ay, number=2,
                            start_date=date(ay_start_year, 2, 10),
                            end_date=date(ay_start_year, 6, 30))

    ay = AcademicYear.objects.create(
        name=ay_name(ay_start_year),
        start_date=date(ay_start_year, 9, 1),
        end_date=date(ay_start_year + 1, 8, 31),
        is_current=True,
    )
    current_sem = Semester.objects.create(
        academic_year=ay, number=sem_number,
        start_date=sem_start, end_date=sem_end, is_current=True,
    )
    if sem_number == 2:   # first semester of the same year, already finished
        Semester.objects.create(academic_year=ay, number=1,
                                start_date=date(ay_start_year, 9, 15),
                                end_date=date(ay_start_year + 1, 1, 31))

    # ─────────────────────────────────────────────────────────
    print("Creating programmes, departments and courses...")
    progs, depts, courses = {}, {}, {}
    for code, name, years, dept_list in PROGRAMMES:
        p = Programme.objects.create(name=name, code=code, duration_years=years)
        progs[code] = p
        depts[code] = [Department.objects.create(name=dn, code=dc, programme=p)
                       for dc, dn in dept_list]
        courses[code] = []
        for c_code, c_name, yr, sem, hrs, d_idx in COURSES[code]:
            courses[code].append(Course.objects.create(
                name=c_name, code=c_code, programme=p,
                department=depts[code][d_idx], year=yr, semester=sem,
                total_credit_hours=Decimal(hrs),
            ))

    # ─────────────────────────────────────────────────────────
    print("Creating users (admin, deans, department heads, teachers)...")
    pw_staff = make_password("teacher123")
    pw_dean = make_password("dean123")
    pw_head = make_password("head123")

    admin_user, created = User.objects.get_or_create(
        username="admin",
        defaults=dict(first_name="System", last_name="Admin",
                      email="admin@eau.edu.et", role="admin",
                      staff_id="EAU-A-001"),
    )
    if not admin_user.is_superuser:
        admin_user.role = "admin"
    admin_user.first_name = admin_user.first_name or "System"
    admin_user.last_name = admin_user.last_name or "Admin"
    admin_user.password = make_password("admin123")
    admin_user.save()

    deans = {}
    dean_names = [("Dr. Alemayehu", "Worku"), ("Dr. Selamawit", "Desta"),
                  ("Dr. Getachew", "Mamo")]
    for i, (code, *_rest) in enumerate(PROGRAMMES, start=1):
        fn, ln = dean_names[i - 1]
        deans[code] = User.objects.create(
            username=f"dean{i}", first_name=fn, last_name=ln,
            email=f"dean{i}@eau.edu.et", role="dean", staff_id=f"EAU-D-00{i}",
            managed_programme=progs[code], password=pw_dean,
        )

    head_names = [("Bekele", "Ayana"), ("Meseret", "Tilahun"), ("Abel", "Kassa"),
                  ("Senait", "Mengistu"), ("Tamrat", "Lulseged"), ("Genet", "Wondimu")]
    h = 0
    for code, *_rest in PROGRAMMES:
        for d in depts[code]:
            fn, ln = head_names[h]
            h += 1
            User.objects.create(
                username=f"head{h}", first_name=fn, last_name=ln,
                email=f"head{h}@eau.edu.et", role="dept_head",
                staff_id=f"EAU-H-00{h}", managed_department=d, password=pw_head,
            )

    teachers = {"AERO": [], "MAINT": [], "MGMT": []}
    teacher_by_username = {}
    for i, (un, fn, ln, prog) in enumerate(TEACHERS, start=1):
        t = User.objects.create(
            username=un, first_name=fn, last_name=ln, email=f"{un}@eau.edu.et",
            role="teacher", staff_id=f"EAU-T-{i:03d}", password=pw_staff,
        )
        teachers[prog].append(t)
        teacher_by_username[un] = t

    # ─────────────────────────────────────────────────────────
    print("Creating sections, students and enrollments...")
    used_names = set()

    def unique_name():
        while True:
            fn, ln = random.choice(FIRST_NAMES), random.choice(LAST_NAMES)
            if (fn, ln) not in used_names:
                used_names.add((fn, ln))
                return fn, ln

    sections = []        # (section, programme code, [students])
    profile = {}         # student pk -> attendance probability
    counter = 1
    for code, *_rest in PROGRAMMES:
        for yr in (1, 2):
            for sec_name in ("A", "B"):
                sec = Section.objects.create(name=sec_name, programme=progs[code],
                                             year=yr, semester=current_sem)
                members = []
                for _ in range(12):
                    fn, ln = unique_name()
                    sid = 10000 + counter
                    st = Student.objects.create(
                        first_name=fn, last_name=ln,
                        student_id=f"UGR/{sid}/{(ay_start_year + 1 - yr) % 100:02d}",
                        email=f"ugr{sid}@student.eau.edu.et",
                        # example.com never delivers mail: safe for a demo
                        parent_email=f"parent.ugr{sid}@example.com",
                        programme=progs[code],
                        department=random.choice(depts[code]),
                    )
                    Enrollment.objects.create(student=st, section=sec, status="active")
                    roll = random.random()
                    if roll < 0.10:       # at risk
                        profile[st.pk] = random.uniform(0.62, 0.78)
                    elif roll < 0.25:     # borderline
                        profile[st.pk] = random.uniform(0.84, 0.90)
                    else:                 # good
                        profile[st.pk] = random.uniform(0.92, 0.99)
                    members.append(st)
                    counter += 1
                sections.append((sec, code, members))

    # A few non-active enrollments so the status filters have something
    for sec, code, members in sections[:3]:
        extra_fn, extra_ln = unique_name()
        sid = 10000 + counter
        counter += 1
        st = Student.objects.create(
            first_name=extra_fn, last_name=extra_ln,
            student_id=f"UGR/{sid}/{ay_start_year % 100:02d}",
            email=f"ugr{sid}@student.eau.edu.et",
            parent_email=f"parent.ugr{sid}@example.com",
            programme=progs[code], is_active=False,
        )
        Enrollment.objects.create(student=st, section=sec,
                                  status=random.choice(["withdrawn", "suspended"]))

    # ─────────────────────────────────────────────────────────
    print("Creating course offerings and weekly teaching schedules...")
    offerings = []       # (offering, members, code, slots)
    pattern_i = 0
    for sec, code, members in sections:
        sec_courses = [c for c in courses[code]
                       if c.year == sec.year and c.semester == sem_number]
        for j, course in enumerate(sec_courses):
            teacher = teachers[code][(j + sec.year) % len(teachers[code])]
            off = CourseOffering.objects.create(course=course, section=sec, teacher=teacher)
            pattern = SLOT_PATTERNS[pattern_i % len(SLOT_PATTERNS)]
            pattern_i += 1
            slots = []
            for k, (dow, st_t, en_t) in enumerate(pattern):
                TeachingSchedule.objects.create(course_offering=off, day_of_week=dow,
                                                start_time=st_t, end_time=en_t)
                # engineering courses: 2nd weekly slot is a practical session
                stype = 'practical' if (k == 1 and code != "MGMT") else 'theory'
                slots.append((dow, st_t, en_t, stype))
            offerings.append((off, members, code, slots))

    # ─────────────────────────────────────────────────────────
    print("Creating attendance records (this takes a moment)...")
    # Teachers whose recent attendance is deliberately missing / late,
    # so the Teacher Monitoring page shows real issues.
    missing_recent = {"teacher3": 3, "teacher7": 2}   # username -> sessions skipped
    late_submitter = "teacher5"

    records = []
    for off, members, code, slots in offerings:
        session_dates = []
        for week in range(WEEKS + 1):
            for dow, st_t, en_t, stype in slots:
                d = sem_start + timedelta(weeks=week, days=dow)
                if d < TODAY:
                    session_dates.append((d, st_t, en_t, stype, week))
        session_dates.sort()

        skip = missing_recent.get(off.teacher.username, 0)
        if skip and off.section.name == "A":
            session_dates = session_dates[:-skip]

        # The app scores attendance as earned hours / the course's full credit
        # hours, so the logged sessions must add up to (at most) that total:
        # a perfect student then scores 100%, never more.
        hours = (off.course.total_credit_hours / len(session_dates)).quantize(
            Decimal('0.1'), rounding=ROUND_DOWN)

        for d, st_t, en_t, stype, week in session_dates:
            # mid-semester dip (exam prep weeks) makes the trend chart interesting
            dip = 0.07 if week in (6, 7) else 0.0
            if off.teacher.username == late_submitter and random.random() < 0.5:
                submitted = aware(d + timedelta(days=random.randint(1, 3)), time(9, 15))
            else:
                end_dt = aware(d, en_t)
                submitted = end_dt + timedelta(minutes=random.randint(5, 180))
            for st in members:
                p = profile[st.pk] - dip
                r = random.random()
                comment = ''
                if r < p:
                    status = 'present'
                elif r < p + (1 - p) * 0.35:
                    status = 'late'
                elif r < p + (1 - p) * 0.55:
                    status = 'excused'
                    comment = random.choice(EXCUSE_REASONS)
                else:
                    status = 'absent'
                records.append(AttendanceRecord(
                    student=st, course_offering=off, date=d, status=status,
                    session_type=stype, hours_attended=hours,
                    recorded_by=off.teacher, comment=comment,
                    submitted_at=submitted,
                ))
    AttendanceRecord.objects.bulk_create(records, batch_size=2000)

    # ─────────────────────────────────────────────────────────
    print("Creating notifications...")
    notes = []
    recent_absences = (AttendanceRecord.objects
                       .filter(status='absent', date__gte=TODAY - timedelta(days=10))
                       .select_related('student', 'course_offering__course',
                                       'course_offering__section__programme')
                       .order_by('-date')[:25])
    for rec in recent_absences:
        prog = rec.course_offering.section.programme
        msg = (f"{rec.student.full_name} ({rec.student.student_id}) was absent from "
               f"{rec.course_offering.course.name} on {rec.date:%d %b %Y}. "
               f"Parent notified by email.")
        created_at = aware(rec.date, time(17, 0))
        for recipient in (admin_user, deans[prog.code]):
            notes.append(Notification(
                recipient=recipient, notification_type='absence', message=msg,
                programme=prog, created_at=created_at,
                is_read=(rec.date < TODAY - timedelta(days=4)),
            ))

    at_risk_students = [st for _s, _c, members in sections for st in members
                        if profile[st.pk] < 0.80]
    for st in at_risk_students:
        prog = st.programme
        msg = (f"Threshold warning: {st.full_name} ({st.student_id}) is below the "
               f"85% minimum attendance in one or more courses and is at risk of "
               f"being barred from the final exam.")
        created_at = aware(TODAY - timedelta(days=random.randint(0, 6)), time(8, 0))
        for recipient in (admin_user, deans[prog.code]):
            notes.append(Notification(
                recipient=recipient, notification_type='threshold', message=msg,
                programme=prog, created_at=created_at, is_read=False,
            ))

    info_msgs = [
        (f"Semester {sem_number} of {ay.name} started on {sem_start:%d %b %Y}. "
         f"Teachers can now submit attendance.", WEEKS * 7),
        ("Weekly attendance report generated for all programmes.", 7),
        ("Weekly attendance report generated for all programmes.", 0),
        ("Reminder: teachers with missing attendance this week have been notified.", 2),
        ("Mid-semester attendance review meeting scheduled with department heads.", 20),
    ]
    for msg, days_ago in info_msgs:
        notes.append(Notification(
            recipient=admin_user, notification_type='info', message=msg,
            created_at=aware(TODAY - timedelta(days=days_ago), time(7, 30)),
            is_read=days_ago > 3,
        ))
    Notification.objects.bulk_create(notes)

    SystemSettings.get()

    # ─────────────────────────────────────────────────────────
    print(f"""
Seeding complete!
   Academic year:   {ay.name} (Semester {sem_number}, started {sem_start:%d %b %Y})
   Programmes:      {Programme.objects.count()}
   Departments:     {Department.objects.count()}
   Courses:         {Course.objects.count()}
   Sections:        {Section.objects.count()}
   Students:        {Student.objects.count()}
   Offerings:       {CourseOffering.objects.count()}
   Schedule slots:  {TeachingSchedule.objects.count()}
   Attendance:      {AttendanceRecord.objects.count()} records
   Notifications:   {Notification.objects.count()}

   Demo logins:
     Admin:       admin / admin123
     Deans:       dean1-3 / dean123      (one per programme)
     Dept heads:  head1-6 / head123      (one per department)
     Teachers:    teacher1-8 / teacher123
""")


if __name__ == "__main__":
    run()
