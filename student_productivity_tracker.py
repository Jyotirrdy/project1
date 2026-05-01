#!/usr/bin/env python3
"""Student Productivity Tracker CLI.

Track study sessions, assignments, and daily goals.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict
from datetime import datetime, date
from pathlib import Path
from typing import List

DATA_FILE = Path("tracker_data.json")


@dataclass
class StudySession:
    subject: str
    minutes: int
    notes: str
    timestamp: str


@dataclass
class Assignment:
    title: str
    subject: str
    due_date: str
    completed: bool = False


@dataclass
class Goal:
    target_minutes: int
    target_sessions: int
    day: str


@dataclass
class TrackerData:
    sessions: List[StudySession]
    assignments: List[Assignment]
    goals: List[Goal]


def load_data() -> TrackerData:
    if not DATA_FILE.exists():
        return TrackerData(sessions=[], assignments=[], goals=[])

    raw = json.loads(DATA_FILE.read_text())
    return TrackerData(
        sessions=[StudySession(**s) for s in raw.get("sessions", [])],
        assignments=[Assignment(**a) for a in raw.get("assignments", [])],
        goals=[Goal(**g) for g in raw.get("goals", [])],
    )


def save_data(data: TrackerData) -> None:
    serializable = {
        "sessions": [asdict(s) for s in data.sessions],
        "assignments": [asdict(a) for a in data.assignments],
        "goals": [asdict(g) for g in data.goals],
    }
    DATA_FILE.write_text(json.dumps(serializable, indent=2))


def add_session(args: argparse.Namespace) -> None:
    data = load_data()
    data.sessions.append(
        StudySession(
            subject=args.subject,
            minutes=args.minutes,
            notes=args.notes or "",
            timestamp=datetime.utcnow().isoformat(timespec="seconds") + "Z",
        )
    )
    save_data(data)
    print("Study session added.")


def add_assignment(args: argparse.Namespace) -> None:
    data = load_data()
    data.assignments.append(
        Assignment(title=args.title, subject=args.subject, due_date=args.due)
    )
    save_data(data)
    print("Assignment added.")


def complete_assignment(args: argparse.Namespace) -> None:
    data = load_data()
    for assignment in data.assignments:
        if assignment.title == args.title:
            assignment.completed = True
            save_data(data)
            print(f"Marked '{args.title}' as completed.")
            return
    print("Assignment not found.")


def set_goal(args: argparse.Namespace) -> None:
    data = load_data()
    today = date.today().isoformat()
    data.goals = [g for g in data.goals if g.day != today]
    data.goals.append(
        Goal(
            target_minutes=args.minutes,
            target_sessions=args.sessions,
            day=today,
        )
    )
    save_data(data)
    print("Today's goal saved.")


def show_dashboard(_: argparse.Namespace) -> None:
    data = load_data()
    today = date.today().isoformat()
    today_sessions = [s for s in data.sessions if s.timestamp.startswith(today)]

    total_minutes = sum(s.minutes for s in today_sessions)
    pending = [a for a in data.assignments if not a.completed]
    completed = [a for a in data.assignments if a.completed]

    goal = next((g for g in data.goals if g.day == today), None)

    print("\n=== Student Productivity Dashboard ===")
    print(f"Date: {today}")
    print(f"Today's study sessions: {len(today_sessions)}")
    print(f"Today's study minutes: {total_minutes}")
    if goal:
        print(
            f"Goal progress: {len(today_sessions)}/{goal.target_sessions} sessions, "
            f"{total_minutes}/{goal.target_minutes} minutes"
        )
    else:
        print("Goal progress: no goal set for today")

    print("\nPending assignments:")
    if pending:
        for a in pending:
            print(f"- {a.title} ({a.subject}) due {a.due_date}")
    else:
        print("- None")

    print(f"\nCompleted assignments: {len(completed)}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Student Productivity Tracker")
    sub = parser.add_subparsers(dest="command", required=True)

    s = sub.add_parser("add-session", help="Log a study session")
    s.add_argument("--subject", required=True)
    s.add_argument("--minutes", required=True, type=int)
    s.add_argument("--notes")
    s.set_defaults(func=add_session)

    a = sub.add_parser("add-assignment", help="Add an assignment")
    a.add_argument("--title", required=True)
    a.add_argument("--subject", required=True)
    a.add_argument("--due", required=True, help="Due date in YYYY-MM-DD")
    a.set_defaults(func=add_assignment)

    c = sub.add_parser("complete-assignment", help="Mark assignment complete")
    c.add_argument("--title", required=True)
    c.set_defaults(func=complete_assignment)

    g = sub.add_parser("set-goal", help="Set daily productivity goal")
    g.add_argument("--minutes", type=int, required=True)
    g.add_argument("--sessions", type=int, required=True)
    g.set_defaults(func=set_goal)

    d = sub.add_parser("dashboard", help="Show progress dashboard")
    d.set_defaults(func=show_dashboard)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
