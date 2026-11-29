"""Unit tests for UI Campus Tool models and GPA logic."""

from datetime import date, timedelta

import pytest

from ui_campus_tool.models import (
    Course, Deadline, Grade,
    calculate_semester_gpa, calculate_cumulative_gpa,
)


class TestGrade:
    @pytest.mark.parametrize("score,expected", [
        (100, Grade.A), (85, Grade.A), (84, Grade.A_MINUS), (80, Grade.A_MINUS),
        (79, Grade.B_PLUS), (75, Grade.B_PLUS), (74, Grade.B), (70, Grade.B),
        (69, Grade.B_MINUS), (65, Grade.B_MINUS), (64, Grade.C_PLUS), (60, Grade.C_PLUS),
        (59, Grade.C), (55, Grade.C), (54, Grade.D), (40, Grade.D),
        (39, Grade.E), (0, Grade.E),
    ])
    def test_from_score_boundaries(self, score, expected):
        assert Grade.from_score(score) == expected

    def test_from_letter(self):
        assert Grade.from_letter("A") == Grade.A
        assert Grade.from_letter("a-") == Grade.A_MINUS
        assert Grade.from_letter("B+") == Grade.B_PLUS
        assert Grade.from_letter("E") == Grade.E

    def test_invalid_letter(self):
        with pytest.raises(ValueError):
            Grade.from_letter("F")


class TestCourse:
    def test_points_from_grade(self):
        assert Course("MK1", "X", 3, 1, grade=Grade.A).grade_points == 4.00

    def test_points_from_score(self):
        assert Course("MK1", "X", 3, 1, score=87).grade_points == 4.00

    def test_weighted(self):
        assert Course("MK1", "X", 3, 1, grade=Grade.B).weighted_points == 9.00

    def test_letter_grade(self):
        assert Course("MK1", "X", 3, 1, grade=Grade.B_PLUS).letter_grade == "B+"

    def test_roundtrip(self):
        c = Course("MK1", "Calc 1", 3, 1, grade=Grade.A, score=90.0)
        r = Course.from_dict(c.to_dict())
        assert (r.code, r.name, r.credits, r.semester, r.grade, r.score) == \
               (c.code, c.name, c.credits, c.semester, c.grade, c.score)


class TestDeadline:
    def test_days_until(self):
        today = date.today()
        assert Deadline("1", "MK1", "T", today + timedelta(days=5)).days_until() == 5
        assert Deadline("2", "MK1", "T", today - timedelta(days=2)).days_until() == -2

    def test_overdue_respects_completed(self):
        d = Deadline("1", "MK1", "T", date.today() - timedelta(days=1))
        assert d.is_overdue is True
        d.completed = True
        assert d.is_overdue is False

    def test_due_soon(self):
        d = Deadline("1", "MK1", "T", date.today() + timedelta(days=2))
        assert d.is_due_soon is True

    def test_roundtrip(self):
        d = Deadline("abc", "MK1", "Quiz", date(2026, 12, 1), "desc", True)
        r = Deadline.from_dict(d.to_dict())
        assert (r.id, r.course_code, r.title, r.due_date, r.description, r.completed) == \
               (d.id, d.course_code, d.title, d.due_date, d.description, d.completed)


class TestGPA:
    def test_semester_gpa(self):
        courses = [
            Course("A", "X", 3, 1, grade=Grade.A),       # 12.0
            Course("B", "Y", 3, 1, grade=Grade.B),       # 9.0
            Course("C", "Z", 3, 2, grade=Grade.A_MINUS), # different sem
        ]
        sem = calculate_semester_gpa(courses, 1)
        assert sem.total_credits == 6
        assert sem.earned_credits == 6
        assert sem.gpa == 3.50

    def test_cumulative_gpa(self):
        courses = [
            Course("A", "X", 3, 1, grade=Grade.A),
            Course("B", "Y", 3, 1, grade=Grade.B),
            Course("C", "Z", 3, 2, grade=Grade.A_MINUS),
        ]
        cum = calculate_cumulative_gpa(courses)
        assert cum.total_credits == 9
        assert cum.gpa == 3.57

    def test_empty(self):
        assert calculate_semester_gpa([], 1).gpa == 0.0
        assert calculate_cumulative_gpa([]).gpa == 0.0

    def test_failing_grade_not_earned(self):
        courses = [
            Course("A", "X", 3, 1, grade=Grade.A),  # 12
            Course("B", "Y", 3, 1, grade=Grade.E),  # 0
        ]
        sem = calculate_semester_gpa(courses, 1)
        assert sem.total_credits == 6
        assert sem.earned_credits == 3
        assert sem.gpa == 2.00