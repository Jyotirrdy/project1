# Student Productivity Tracker

A lightweight command-line project to help students track study sessions, assignments, and daily goals.

## Features
- Add study sessions (subject, minutes, notes)
- Add and complete assignments
- Set daily goals (minutes + number of sessions)
- View a simple dashboard for today's productivity
- Data persistence in local JSON (`tracker_data.json`)

## Quick start
```bash
python3 student_productivity_tracker.py --help
```

### Example usage
```bash
python3 student_productivity_tracker.py add-session --subject Math --minutes 60 --notes "Algebra revision"
python3 student_productivity_tracker.py add-assignment --title "Lab Report" --subject Physics --due 2026-05-05
python3 student_productivity_tracker.py set-goal --minutes 180 --sessions 3
python3 student_productivity_tracker.py dashboard
python3 student_productivity_tracker.py complete-assignment --title "Lab Report"
```

## Project structure
- `student_productivity_tracker.py` - CLI app
- `tracker_data.json` - auto-generated local data store
