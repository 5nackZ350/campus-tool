"""
Data models for UI Campus Tool.
"""

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional
import json


class Grade(Enum):
    A = ("A", 4.00, 85, 100)
    A_MINUS = ("A-", 3.70, 80, 84)
    B_PLUS = ("B+", 3.30, 75, 79)
    B = ("B", 3.00, 70, 74)
    B_MINUS = ("B-", 2.70, 65, 69)
    C_PLUS = ("C+", 2.30, 60, 64)
    C = ("C", 2.00, 55, 59)
    D = ("D", 1.00, 40, 54)
    E = ("E", 0.00, 0, 39)

    def __init__(self, letter: str, points: float, min_score: int, max_score: int):
        self.letter = letter
        self.points = points
        self.min_score = min_score
        self.max_score = max_score

    @classmethod
    def from_score(cls, score: float) -> "Grade":
        for grade in cls:
            if grade.min_score <= score <= grade.max_score:
                return grade
        return cls.E

    @classmethod
    def from_letter(cls, letter: str) -> "Grade":
        for grade in cls:
            if grade.letter == letter.upper():
                return grade
        raise ValueError(f"Invalid grade letter: {letter}")


@dataclass
class Course:
    code: str
    name: str
    credits: int
    semester: int
    grade: Optional[Grade] = None
    score: Optional[float] = None

    @property
    def grade_points(self) -> float:
        if self.grade:
            return self.grade.points
        if self.score is not None:
            return Grade.from_score(self.score).points
        return 0.0

    @property
    def weighted_points(self) -> float:
        return self.grade_points * self.credits

    @property
    def letter_grade(self) -> str:
        if self.grade:
            return self.grade.letter
        if self.score is not None:
            return Grade.from_score(self.score).letter
        return "-"

    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "name": self.name,
            "credits": self.credits,
            "semester": self.semester,
            "grade": self.grade.letter if self.grade else None,
            "score": self.score,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Course":
        grade = Grade.from_letter(data["grade"]) if data.get("grade") else None
        return cls(
            code=data["code"],
            name=data["name"],
            credits=data["credits"],
            semester=data["semester"],
            grade=grade,
            score=data.get("score"),
        )


@dataclass
class Deadline:
    id: str
    course_code: str
    title: str
    due_date: date
    description: str = ""
    completed: bool = False
    created_at: datetime = field(default_factory=datetime.now)

    def days_until(self, reference: Optional[date] = None) -> int:
        ref = reference or date.today()
        return (self.due_date - ref).days

    @property
    def is_overdue(self) -> bool:
        return self.days_until() < 0 and not self.completed

    @property
    def is_due_soon(self) -> bool:
        return 0 <= self.days_until() <= 3 and not self.completed

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "course_code": self.course_code,
            "title": self.title,
            "due_date": self.due_date.isoformat(),
            "description": self.description,
            "completed": self.completed,
            "created_at": self.created_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Deadline":
        return cls(
            id=data["id"],
            course_code=data["course_code"],
            title=data["title"],
            due_date=date.fromisoformat(data["due_date"]),
            description=data.get("description", ""),
            completed=data.get("completed", False),
            created_at=datetime.fromisoformat(data["created_at"]),
        )


@dataclass
class ScheduleEntry:
    id: str
    course_code: str
    day: str
    start_time: str
    end_time: str
    room: str = ""
    lecturer: str = ""
    type: str = "Class"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "course_code": self.course_code,
            "day": self.day,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "room": self.room,
            "lecturer": self.lecturer,
            "type": self.type,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ScheduleEntry":
        return cls(
            id=data["id"],
            course_code=data["course_code"],
            day=data["day"],
            start_time=data["start_time"],
            end_time=data["end_time"],
            room=data.get("room", ""),
            lecturer=data.get("lecturer", ""),
            type=data.get("type", "Class"),
        )


def calculate_semester_gpa(courses: list[Course], semester: int):
    sem_courses = [c for c in courses if c.semester == semester and c.grade is not None]
    if not sem_courses:
        return type("SemesterGPA", (), {"semester": semester, "total_credits": 0, "earned_credits": 0, "total_points": 0.0, "gpa": 0.0, "courses": []})()

    total_credits = sum(c.credits for c in sem_courses)
    earned_credits = sum(c.credits for c in sem_courses if c.grade.points > 0)
    total_points = sum(c.weighted_points for c in sem_courses)
    gpa = total_points / total_credits if total_credits > 0 else 0.0

    return type("SemesterGPA", (), {
        "semester": semester,
        "total_credits": total_credits,
        "earned_credits": earned_credits,
        "total_points": total_points,
        "gpa": round(gpa, 2),
        "courses": sem_courses,
    })()


def calculate_cumulative_gpa(courses: list[Course]):
    graded_courses = [c for c in courses if c.grade is not None]
    if not graded_courses:
        return type("SemesterGPA", (), {"semester": 0, "total_credits": 0, "earned_credits": 0, "total_points": 0.0, "gpa": 0.0, "courses": []})()

    total_credits = sum(c.credits for c in graded_courses)
    earned_credits = sum(c.credits for c in graded_courses if c.grade.points > 0)
    total_points = sum(c.weighted_points for c in graded_courses)
    gpa = total_points / total_credits if total_credits > 0 else 0.0

    return type("SemesterGPA", (), {
        "semester": 0,
        "total_credits": total_credits,
        "earned_credits": earned_credits,
        "total_points": total_points,
        "gpa": round(gpa, 2),
        "courses": graded_courses,
    })()