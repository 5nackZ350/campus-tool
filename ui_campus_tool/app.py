"""
Main TUI application for UI Campus Tool.
"""

from datetime import date
from typing import Optional
import uuid

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import (
    Header, Footer, TabbedContent, TabPane, DataTable,
    Button, Input, Select, Label, TextArea,
)

from .models import (
    Course, Deadline, ScheduleEntry, Grade,
    calculate_semester_gpa, calculate_cumulative_gpa,
)
from .storage import get_storage


# Sample curriculum (~40 credits across first year, 3 credits per course)
SAMPLE_COURSES = [
    Course("MK101", "Calculus 1", 3, 1),
    Course("MK102", "Discrete Mathematics 1", 3, 1),
    Course("MK103", "Programming Foundation 1", 3, 1),
    Course("MK104", "Introduction to Digital Systems", 3, 1),
    Course("MK201", "Linear Algebra", 3, 2),
    Course("MK202", "Programming Foundation 2", 3, 2),
    Course("MK203", "Discrete Mathematics 2", 3, 2),
    Course("MK204", "Introduction to Computer Organization", 3, 2),
    Course("MK301", "Calculus 2", 3, 3),
    Course("MK302", "Data Structures & Algorithms", 3, 3),
    Course("MK303", "Statistics & Probability", 3, 3),
    Course("MK401", "Operating Systems", 3, 4),
    Course("MK402", "Database Systems", 3, 4),
    Course("MK403", "Computer Networks", 3, 4),
]


# ---------- Select widgets ----------

class CourseSelect(Select):
    def __init__(self, courses: list[Course], *args, **kwargs):
        options = [(f"{c.code} - {c.name}", c.code) for c in courses]
        kwargs.setdefault("allow_blank", True)
        kwargs.setdefault("prompt", "Select a course")
        super().__init__(options, *args, **kwargs)

class GradeSelect(Select):
    GRADE_OPTIONS = [
        ("A  (4.00) — 85-100", "A"),
        ("A- (3.70) — 80-84", "A-"),
        ("B+ (3.30) — 75-79", "B+"),
        ("B  (3.00) — 70-74", "B"),
        ("B- (2.70) — 65-69", "B-"),
        ("C+ (2.30) — 60-64", "C+"),
        ("C  (2.00) — 55-59", "C"),
        ("D  (1.00) — 40-54", "D"),
        ("E  (0.00) — 0-39", "E"),
    ]

    def __init__(self, *args, **kwargs):
        super().__init__(self.GRADE_OPTIONS, *args, **kwargs)


class DaySelect(Select):
    DAY_OPTIONS = [(d, d) for d in
                   ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")]

    def __init__(self, *args, **kwargs):
        super().__init__(self.DAY_OPTIONS, *args, **kwargs)


class TypeSelect(Select):
    TYPE_OPTIONS = [("Class", "Class"), ("Lab", "Lab"), ("Tutorial", "Tutorial")]

    def __init__(self, *args, **kwargs):
        super().__init__(self.TYPE_OPTIONS, *args, **kwargs)


# ---------- Modal screens ----------

class AddCourseScreen(ModalScreen):
    def __init__(self, course: Optional[Course] = None):
        super().__init__()
        self.course = course
        self.is_edit = course is not None

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="modal-container"):
            yield Label("Edit Course" if self.is_edit else "Add Course", id="modal-title")
            yield Label("Code")
            yield Input(placeholder="e.g. MK101", id="code",
                        value=self.course.code if self.course else "")
            yield Label("Name")
            yield Input(placeholder="e.g. Calculus 1", id="name",
                        value=self.course.name if self.course else "")
            yield Label("Credits")
            yield Input(placeholder="3", id="credits", type="integer",
                        value=str(self.course.credits) if self.course else "3")
            yield Label("Semester")
            yield Input(placeholder="1", id="semester", type="integer",
                        value=str(self.course.semester) if self.course else "1")
            with Horizontal(id="modal-buttons"):
                yield Button("Save", variant="primary", id="save")
                yield Button("Cancel", id="cancel")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id != "save":
            self.dismiss(None)
            return
        code = self.query_one("#code", Input).value.strip()
        name = self.query_one("#name", Input).value.strip()
        credits_raw = self.query_one("#credits", Input).value.strip()
        semester_raw = self.query_one("#semester", Input).value.strip()

        if not code or not name:
            self.notify("Code and name are required", severity="error")
            return
        try:
            credits = int(credits_raw)
            semester = int(semester_raw)
            assert credits > 0 and semester > 0
        except (ValueError, AssertionError):
            self.notify("Credits and semester must be positive integers", severity="error")
            return

        self.dismiss(Course(code=code, name=name, credits=credits, semester=semester))


class AddGradeScreen(ModalScreen):
    def __init__(self, course: Course):
        super().__init__()
        self.course = course

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="modal-container"):
            yield Label(f"Grade — {self.course.name}", id="modal-title")
            yield Label("Letter grade")
            yield GradeSelect(id="grade",
                              value=self.course.grade.letter if self.course.grade else "A")
            yield Label("Numeric score (optional, 0-100)")
            yield Input(placeholder="e.g. 87", id="score", type="number",
                        value=str(self.course.score) if self.course.score is not None else "")
            with Horizontal(id="modal-buttons"):
                yield Button("Save", variant="primary", id="save")
                yield Button("Cancel", id="cancel")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id != "save":
            self.dismiss(None)
            return
        letter = self.query_one("#grade", GradeSelect).value
        score_raw = self.query_one("#score", Input).value.strip()

        grade = Grade.from_letter(letter)
        score = None
        if score_raw:
            try:
                score = float(score_raw)
            except ValueError:
                self.notify("Score must be a number", severity="error")
                return
            if not 0 <= score <= 100:
                self.notify("Score must be between 0 and 100", severity="error")
                return
            converted = Grade.from_score(score)
            if converted != grade:
                self.notify(
                    f"Note: {score:g} actually maps to {converted.letter}, not {grade.letter}",
                    severity="warning", timeout=5,
                )

        self.dismiss((grade, score))


class AddDeadlineScreen(ModalScreen):
    def __init__(self, deadline: Optional[Deadline] = None, courses: Optional[list[Course]] = None):
        super().__init__()
        self.deadline = deadline
        self.courses = courses or []
        self.is_edit = deadline is not None

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="modal-container"):
            yield Label("Edit Deadline" if self.is_edit else "Add Deadline", id="modal-title")
            yield Label("Course")
            yield CourseSelect(self.courses, id="course")
            yield Label("Title")
            yield Input(placeholder="e.g. Midterm Exam", id="title",
                        value=self.deadline.title if self.deadline else "")
            yield Label("Due date (YYYY-MM-DD)")
            yield Input(placeholder="2026-12-15", id="due_date",
                        value=self.deadline.due_date.isoformat() if self.deadline else "")
            yield Label("Description (optional)")
            yield TextArea(self.deadline.description if self.deadline else "", id="description")
            with Horizontal(id="modal-buttons"):
                yield Button("Save", variant="primary", id="save")
                yield Button("Cancel", id="cancel")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id != "save":
            self.dismiss(None)
            return
        course_code = self.query_one("#course", CourseSelect).value
        title = self.query_one("#title", Input).value.strip()
        due_raw = self.query_one("#due_date", Input).value.strip()
        description = self.query_one("#description", TextArea).text.strip()

        if course_code is Select.BLANK or not course_code:
            self.notify("Choose a course", severity="error")
            return
        if not title or not due_raw:
            self.notify("Title and due date are required", severity="error")
            return
        try:
            due_date = date.fromisoformat(due_raw)
        except ValueError:
            self.notify("Invalid date — use YYYY-MM-DD", severity="error")
            return

        self.dismiss(Deadline(
            id=self.deadline.id if self.is_edit else uuid.uuid4().hex[:8],
            course_code=course_code,
            title=title,
            due_date=due_date,
            description=description,
            completed=self.deadline.completed if self.is_edit else False,
        ))


class AddScheduleScreen(ModalScreen):
    def __init__(self, entry: Optional[ScheduleEntry] = None,
                 courses: Optional[list[Course]] = None):
        super().__init__()
        self.entry = entry
        self.courses = courses or []
        self.is_edit = entry is not None

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="modal-container"):
            yield Label("Edit Class" if self.is_edit else "Add Class", id="modal-title")
            yield Label("Course")
            yield CourseSelect(self.courses, id="course")
            yield Label("Day")
            yield DaySelect(id="day", value=self.entry.day if self.entry else "Monday")
            yield Label("Start time (HH:MM)")
            yield Input(placeholder="08:00", id="start_time",
                        value=self.entry.start_time if self.entry else "08:00")
            yield Label("End time (HH:MM)")
            yield Input(placeholder="10:00", id="end_time",
                        value=self.entry.end_time if self.entry else "10:00")
            yield Label("Room")
            yield Input(placeholder="A101", id="room",
                        value=self.entry.room if self.entry else "")
            yield Label("Lecturer")
            yield Input(placeholder="Dr. Budi", id="lecturer",
                        value=self.entry.lecturer if self.entry else "")
            yield Label("Type")
            yield TypeSelect(id="type", value=self.entry.type if self.entry else "Class")
            with Horizontal(id="modal-buttons"):
                yield Button("Save", variant="primary", id="save")
                yield Button("Cancel", id="cancel")

    @staticmethod
    def _valid_time(value: str) -> bool:
        try:
            h, m = value.split(":")
            return 0 <= int(h) <= 23 and 0 <= int(m) <= 59
        except (ValueError, AttributeError):
            return False

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id != "save":
            self.dismiss(None)
            return
        course_code = self.query_one("#course", CourseSelect).value
        day = self.query_one("#day", DaySelect).value
        start = self.query_one("#start_time", Input).value.strip()
        end = self.query_one("#end_time", Input).value.strip()
        room = self.query_one("#room", Input).value.strip()
        lecturer = self.query_one("#lecturer", Input).value.strip()
        type_ = self.query_one("#type", TypeSelect).value

        if course_code is Select.BLANK or not course_code:
            self.notify("Choose a course", severity="error")
            return
        if not self._valid_time(start) or not self._valid_time(end):
            self.notify("Times must be HH:MM (e.g. 08:00)", severity="error")
            return
        if start >= end:
            self.notify("Start time must be before end time", severity="error")
            return

        self.dismiss(ScheduleEntry(
            id=self.entry.id if self.is_edit else uuid.uuid4().hex[:8],
            course_code=course_code,
            day=day,
            start_time=start,
            end_time=end,
            room=room,
            lecturer=lecturer,
            type=type_,
        ))


class ConfirmScreen(ModalScreen):
    def __init__(self, message: str):
        super().__init__()
        self.message = message

    def compose(self) -> ComposeResult:
        with Container(id="modal-container"):
            yield Label("Confirm delete", id="modal-title")
            yield Label(self.message, id="confirm-message")
            with Horizontal(id="modal-buttons"):
                yield Button("Delete", variant="error", id="confirm")
                yield Button("Cancel", id="cancel")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss(event.button.id == "confirm")


# ---------- Main app ----------

class UICampusToolApp(App):
    TITLE = "UI Campus Tool"
    SUB_TITLE = "Schedule • Deadlines • GPA"

    CSS = """
    Screen { background: $surface; }

    ModalScreen {
        align: center middle;
        background: $background 60%;
    }
    #modal-container {
        width: 72;
        max-height: 90%;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
        overflow-y: auto;
    }
    #modal-title {
        text-align: center;
        text-style: bold;
        color: $primary;
        margin-bottom: 1;
        width: 100%;
    }
    #confirm-message { text-align: center; margin: 1 0; width: 100%; }
    #modal-buttons { margin-top: 1; align: center middle; height: auto; }
    #modal-buttons Button { margin: 0 1; min-width: 12; }

    TabbedContent { height: 1fr; }
    TabPane { padding: 1 2; }

    #schedule-toolbar, #deadlines-toolbar, #courses-toolbar, #gpa-toolbar {
        height: auto;
        margin-bottom: 1;
    }
    #schedule-toolbar Button, #deadlines-toolbar Button,
    #courses-toolbar Button, #gpa-toolbar Button {
        margin-right: 1;
        min-width: 16;
    }
    DataTable { height: 1fr; }

    #gpa-cards { height: auto; }
    .gpa-card {
        border: round $primary;
        padding: 0 1;
        margin-right: 1;
        width: 24;
        height: auto;
    }
    .gpa-value {
        text-align: center;
        text-style: bold;
        color: $success;
        width: 100%;
    }
    .gpa-label { text-align: center; color: $text-muted; width: 100%; }

    #grade-details-title {
        margin-top: 1;
        text-style: bold;
        color: $accent;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("ctrl+n", "new_item", "New"),
        Binding("ctrl+e", "edit_item", "Edit"),
        Binding("ctrl+d", "delete_item", "Delete"),
        Binding("f1", "help", "Help"),
    ]

    def __init__(self):
        super().__init__()
        self.storage = get_storage()
        self.courses: list[Course] = []
        self.deadlines: list[Deadline] = []
        self.schedule: list[ScheduleEntry] = []

    # ----- lifecycle -----

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with TabbedContent(id="tabs"):
            with TabPane("📅 Schedule", id="tab-schedule"):
                with Vertical():
                    with Horizontal(id="schedule-toolbar"):
                        yield Button("Add class", id="schedule-add", variant="primary")
                        yield Button("Edit", id="schedule-edit")
                        yield Button("Delete", id="schedule-delete", variant="error")
                    yield DataTable(id="schedule-table", cursor_type="row")
            with TabPane("🔔 Deadlines", id="tab-deadlines"):
                with Vertical():
                    with Horizontal(id="deadlines-toolbar"):
                        yield Button("Add deadline", id="deadlines-add", variant="primary")
                        yield Button("Toggle done", id="deadlines-toggle")
                        yield Button("Delete", id="deadlines-delete", variant="error")
                    yield DataTable(id="deadlines-table", cursor_type="row")
            with TabPane("📊 GPA", id="tab-gpa"):
                with Vertical():
                    with Horizontal(id="gpa-toolbar"):
                        yield Button("Set grade", id="gpa-set-grade", variant="primary")
                        yield Button("Recalculate", id="gpa-recalc")
                    with Horizontal(id="gpa-cards"):
                        with Container(classes="gpa-card"):
                            yield Label("Cumulative IPK", classes="gpa-label")
                            yield Label("0.00", id="cumulative-gpa", classes="gpa-value")
                            yield Label("0 / 0 credits", id="cumulative-credits", classes="gpa-label")
                        yield Container(id="semester-gpa-container")
                    yield Label("Grade details", id="grade-details-title")
                    yield DataTable(id="gpa-table", cursor_type="row")
            with TabPane("📚 Courses", id="tab-courses"):
                with Vertical():
                    with Horizontal(id="courses-toolbar"):
                        yield Button("Add course", id="courses-add", variant="primary")
                        yield Button("Edit", id="courses-edit")
                        yield Button("Delete", id="courses-delete", variant="error")
                    yield DataTable(id="courses-table", cursor_type="row")
        yield Footer()

    def on_mount(self) -> None:
        self.load_data()
        self.refresh_all()

    # ----- data -----

    def load_data(self) -> None:
        self.courses = self.storage.load_courses()
        self.deadlines = self.storage.load_deadlines()
        self.schedule = self.storage.load_schedule()
        if not self.courses:
            self.courses = list(SAMPLE_COURSES)
            self.save_data()

    def save_data(self) -> None:
        self.storage.save_courses(self.courses)
        self.storage.save_deadlines(self.deadlines)
        self.storage.save_schedule(self.schedule)

    def refresh_all(self) -> None:
        self.refresh_schedule()
        self.refresh_deadlines()
        self.refresh_gpa()
        self.refresh_courses()

    def current_tab(self) -> str:
        try:
            return self.query_one(TabbedContent).active.replace("tab-", "")
        except Exception:
            return "schedule"

    def selected_key(self, table_id: str) -> Optional[str]:
        table = self.query_one(f"#{table_id}", DataTable)
        if not table.rows:
            return None
        idx = table.cursor_row
        if idx < 0 or idx >= len(table.rows):
            return None
        return str(list(table.rows.keys())[idx])

    # ----- rendering -----

    def refresh_schedule(self) -> None:
        table = self.query_one("#schedule-table", DataTable)
        table.clear(columns=True)
        table.add_columns("Day", "Time", "Course", "Room", "Lecturer", "Type")
        order = {d: i for i, d in enumerate(
            ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"))}
        for e in sorted(self.schedule, key=lambda s: (order.get(s.day, 99), s.start_time)):
            course = next((c for c in self.courses if c.code == e.course_code), None)
            table.add_row(
                e.day, f"{e.start_time}-{e.end_time}",
                course.name if course else e.course_code,
                e.room or "-", e.lecturer or "-", e.type,
                key=e.id,
            )

    def refresh_deadlines(self) -> None:
        table = self.query_one("#deadlines-table", DataTable)
        table.clear(columns=True)
        table.add_columns("Status", "Due", "Course", "Title", "Days")
        for d in sorted(self.deadlines, key=lambda x: x.due_date):
            course = next((c for c in self.courses if c.code == d.course_code), None)
            days = d.days_until()
            if d.completed:
                status = "✔ done"
            elif d.is_overdue:
                status = "⚠ OVERDUE"
            elif d.is_due_soon:
                status = f"🔔 {days}d"
            else:
                status = f"📅 {days}d"
            table.add_row(
                status,
                d.due_date.strftime("%Y-%m-%d %a"),
                course.name if course else d.course_code,
                d.title,
                str(days),
                key=d.id,
            )

    def refresh_gpa(self) -> None:
        cum = calculate_cumulative_gpa(self.courses)
        self.query_one("#cumulative-gpa", Label).update(f"{cum.gpa:.2f}")
        self.query_one("#cumulative-credits", Label).update(
            f"{cum.earned_credits} / {cum.total_credits} credits")

        container = self.query_one("#semester-gpa-container", Container)
        container.remove_children()
        max_sem = max((c.semester for c in self.courses), default=1)
        cards = [
            Container(
                Label(f"Semester {sem} GPA", classes="gpa-label"),
                Label(f"{gpa:.2f}", classes="gpa-value"),
                Label(f"{gpa_obj.earned_credits} / {gpa_obj.total_credits} credits",
                      classes="gpa-label"),
                classes="gpa-card",
            )
            for sem in range(1, max_sem + 1)
            for gpa_obj in [calculate_semester_gpa(self.courses, sem)]
            for gpa in [gpa_obj.gpa]
            if gpa_obj.total_credits > 0
        ]
        if cards:
            container.mount(*cards)

        table = self.query_one("#gpa-table", DataTable)
        table.clear(columns=True)
        table.add_columns("Course", "Sem", "SKS", "Score", "Grade", "Points", "Weighted")
        for c in sorted(self.courses, key=lambda x: (x.semester, x.code)):
            table.add_row(
                c.name, str(c.semester), str(c.credits),
                f"{c.score:.1f}" if c.score is not None else "-",
                c.letter_grade, f"{c.grade_points:.2f}", f"{c.weighted_points:.2f}",
                key=c.code,
            )

    def refresh_courses(self) -> None:
        table = self.query_one("#courses-table", DataTable)
        table.clear(columns=True)
        table.add_columns("Code", "Name", "Credits", "Semester", "Grade", "Score")
        for c in sorted(self.courses, key=lambda x: (x.semester, x.code)):
            table.add_row(
                c.code, c.name, str(c.credits), str(c.semester),
                c.letter_grade,
                f"{c.score:.1f}" if c.score is not None else "-",
                key=c.code,
            )

    # ----- events -----

    def on_tabbed_content_tab_activated(self, event: TabbedContent.TabActivated) -> None:
        self.refresh_all()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id
        handlers = {
            "schedule-add": self.add_schedule,
            "schedule-edit": self.edit_schedule,
            "schedule-delete": self.delete_schedule,
            "deadlines-add": self.add_deadline,
            "deadlines-toggle": self.toggle_deadline,
            "deadlines-delete": self.delete_deadline,
            "gpa-set-grade": self.set_grade,
            "gpa-recalc": self.refresh_gpa,
            "courses-add": self.add_course,
            "courses-edit": self.edit_course,
            "courses-delete": self.delete_course,
        }
        handler = handlers.get(bid)
        if handler:
            handler()

    # ----- schedule actions -----

    def add_schedule(self) -> None:
        self.push_screen(AddScheduleScreen(courses=self.courses), self._saved_schedule)

    def _saved_schedule(self, entry: Optional[ScheduleEntry]) -> None:
        if not entry:
            return
        self.schedule.append(entry)
        self.save_data()
        self.refresh_schedule()
        self.notify("Class added")

    def edit_schedule(self) -> None:
        key = self.selected_key("schedule-table")
        entry = next((e for e in self.schedule if e.id == key), None)
        if not entry:
            self.notify("Select a row first", severity="warning")
            return
        self.push_screen(
            AddScheduleScreen(entry, self.courses),
            lambda res: self._edited_schedule(entry.id, res),
        )

    def _edited_schedule(self, entry_id: str, entry: Optional[ScheduleEntry]) -> None:
        if not entry:
            return
        for i, e in enumerate(self.schedule):
            if e.id == entry_id:
                self.schedule[i] = entry
                break
        self.save_data()
        self.refresh_schedule()
        self.notify("Class updated")

    def delete_schedule(self) -> None:
        key = self.selected_key("schedule-table")
        entry = next((e for e in self.schedule if e.id == key), None)
        if not entry:
            self.notify("Select a row first", severity="warning")
            return
        self.push_screen(
            ConfirmScreen(f"Delete {entry.day} {entry.start_time}-{entry.end_time}?"),
            lambda ok: self._deleted_schedule(entry.id, ok),
        )

    def _deleted_schedule(self, entry_id: str, ok: bool) -> None:
        if ok:
            self.schedule = [e for e in self.schedule if e.id != entry_id]
            self.save_data()
            self.refresh_schedule()
            self.notify("Deleted")

    # ----- deadline actions -----

    def add_deadline(self) -> None:
        self.push_screen(AddDeadlineScreen(courses=self.courses), self._saved_deadline)

    def _saved_deadline(self, deadline: Optional[Deadline]) -> None:
        if not deadline:
            return
        self.deadlines.append(deadline)
        self.save_data()
        self.refresh_deadlines()
        self.notify("Deadline added")

    def toggle_deadline(self) -> None:
        key = self.selected_key("deadlines-table")
        for d in self.deadlines:
            if d.id == key:
                d.completed = not d.completed
                self.save_data()
                self.refresh_deadlines()
                self.notify("Marked done" if d.completed else "Marked not done")
                return
        self.notify("Select a row first", severity="warning")

    def delete_deadline(self) -> None:
        key = self.selected_key("deadlines-table")
        d = next((x for x in self.deadlines if x.id == key), None)
        if not d:
            self.notify("Select a row first", severity="warning")
            return
        self.push_screen(
            ConfirmScreen(f"Delete '{d.title}'?"),
            lambda ok: self._deleted_deadline(d.id, ok),
        )

    def _deleted_deadline(self, deadline_id: str, ok: bool) -> None:
        if ok:
            self.deadlines = [d for d in self.deadlines if d.id != deadline_id]
            self.save_data()
            self.refresh_deadlines()
            self.notify("Deleted")

    # ----- grade / course actions -----

    def set_grade(self) -> None:
        tab = self.current_tab()
        key = self.selected_key("courses-table" if tab == "courses" else "gpa-table")
        course = next((c for c in self.courses if c.code == key), None)
        if not course:
            self.notify("Select a course first", severity="warning")
            return
        self.push_screen(AddGradeScreen(course), lambda res: self._saved_grade(course, res))

    def _saved_grade(self, course: Course, result) -> None:
        if not result:
            return
        grade, score = result
        course.grade = grade
        course.score = score
        self.save_data()
        self.refresh_courses()
        self.refresh_gpa()
        self.notify(f"Grade set: {grade.letter}")

    def add_course(self) -> None:
        self.push_screen(AddCourseScreen(), self._saved_course)

    def _saved_course(self, course: Optional[Course]) -> None:
        if not course:
            return
        if any(c.code == course.code for c in self.courses):
            self.notify(f"{course.code} already exists", severity="error")
            return
        self.courses.append(course)
        self.save_data()
        self.refresh_courses()
        self.refresh_gpa()
        self.notify("Course added")

    def edit_course(self) -> None:
        key = self.selected_key("courses-table")
        course = next((c for c in self.courses if c.code == key), None)
        if not course:
            self.notify("Select a course first", severity="warning")
            return
        self.push_screen(AddCourseScreen(course),
                         lambda c: self._edited_course(course.code, c))

    def _edited_course(self, old_code: str, course: Optional[Course]) -> None:
        if not course:
            return
        idx = next(i for i, c in enumerate(self.courses) if c.code == old_code)
        if old_code == course.code:
            course.grade = self.courses[idx].grade
            course.score = self.courses[idx].score
        self.courses[idx] = course
        if old_code != course.code:
            for d in self.deadlines:
                if d.course_code == old_code:
                    d.course_code = course.code
            for s in self.schedule:
                if s.course_code == old_code:
                    s.course_code = course.code
        self.save_data()
        self.refresh_all()
        self.notify("Course updated")

    def delete_course(self) -> None:
        key = self.selected_key("courses-table")
        course = next((c for c in self.courses if c.code == key), None)
        if not course:
            self.notify("Select a course first", severity="warning")
            return
        self.push_screen(
            ConfirmScreen(f"Delete '{course.name}' and its deadlines/schedule?"),
            lambda ok: self._deleted_course(course.code, ok),
        )

    def _deleted_course(self, code: str, ok: bool) -> None:
        if ok:
            self.courses = [c for c in self.courses if c.code != code]
            self.deadlines = [d for d in self.deadlines if d.course_code != code]
            self.schedule = [s for s in self.schedule if s.course_code != code]
            self.save_data()
            self.refresh_all()
            self.notify("Deleted")

    # ----- keyboard actions -----

    def action_new_item(self) -> None:
        {
            "schedule": self.add_schedule,
            "deadlines": self.add_deadline,
            "gpa": self.set_grade,
            "courses": self.add_course,
        }.get(self.current_tab(), lambda: None)()

    def action_edit_item(self) -> None:
        {
            "schedule": self.edit_schedule,
            "deadlines": self.toggle_deadline,
            "gpa": self.set_grade,
            "courses": self.edit_course,
        }.get(self.current_tab(), lambda: None)()

    def action_delete_item(self) -> None:
        {
            "schedule": self.delete_schedule,
            "deadlines": self.delete_deadline,
            "gpa": self.delete_course,
            "courses": self.delete_course,
        }.get(self.current_tab(), lambda: None)()

    def action_help(self) -> None:
        self.notify(
            "Tab: switch tabs · Ctrl+N new · Ctrl+E edit/toggle · Ctrl+D delete · Q quit",
            timeout=6,
        )


def main() -> None:
    UICampusToolApp().run()


if __name__ == "__main__":
    main()