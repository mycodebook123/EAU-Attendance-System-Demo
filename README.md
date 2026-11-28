# EAU Attendance Management System (Demo)

Full-stack attendance tracking system built for Ethiopian Aviation University.
This is a portfolio demo with realistic seeded data: every dashboard, chart,
report and alert shows live-looking data.

## Features
- Role-based portals: Admin, Dean, Department Head and Teacher
- Attendance logging by course, section and session (theory / practical)
- Dashboards: status distribution, attendance by course, weekly trends
- At-risk detection against the 85% minimum attendance rule
- Teacher monitoring: missed or late attendance submissions
- PDF and Excel reports, Excel attendance templates and import
- Notifications for absences and threshold warnings

## Stack
- **Backend:** Django 6, Django REST Framework, JWT auth, PostgreSQL
- **Frontend:** React, Vite, TypeScript, Tailwind CSS, Recharts

## Demo logins
| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Dean (one per programme) | `dean1` to `dean3` | `dean123` |
| Department head | `head1` to `head6` | `head123` |
| Teacher | `teacher1` to `teacher8` | `teacher123` |

## Run locally

### Backend
```bash
cd backend
cp .env.example .env        # fill in your database details
pip install -r requirements.txt
python manage.py migrate
python seed.py              # loads the demo data (deletes existing data)
python manage.py runserver
```

### Frontend
```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

## Demo data
`python seed.py` creates 3 programmes, 6 departments, 43 courses, 144 students,
32 course offerings with weekly schedules, about 10,000 attendance records over
12 weeks, and notifications. Dates are relative to the day you run it, so the
current semester always looks live. Seeding never sends emails or messages.

## Deployment
- **Database:** Neon (set `DATABASE_URL` to the connection string)
- **Backend:** Render, root `backend`
  - Build: `pip install -r requirements.txt && python manage.py migrate && python seed.py`
  - Start: `gunicorn sams.wsgi:application`
- **Frontend:** Vercel, root `frontend`, env `VITE_API_URL=https://<backend>/api`
