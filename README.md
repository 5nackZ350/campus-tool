# 🎓 UI Campus Tool

> A modern terminal-based campus companion for **Universitas Indonesia** students — manage your class schedule, track deadlines, and calculate GPA with UI's official grading scale.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![UI](https://img.shields.io/badge/Universitas-Indonesia-yellow.svg)](https://ui.ac.id)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📅 **Class Schedule** | Weekly view with day/time sorting, room & lecturer info |
| 🔔 **Deadline Tracker** | Color-coded urgency (overdue → due soon → upcoming), mark complete |
| 📊 **GPA Calculator** | **Official UI grading scale** (A=4.00, A-=3.70, B+=3.30, etc.) — per-semester & cumulative IPK |
| 📚 **Course Manager** | Add/edit/delete courses with credits & semester |
| 💾 **Auto-save** | All data persists locally in JSON |
| ⌨️ **Keyboard-driven** | Shortcuts for power users (Ctrl+N/E/D, Tab navigation) |

---

## 🎨 Screenshots

### Schedule Tab
```
┌─────────────────────────────────────────────────────────────┐
│ 📅 Schedule    🔔 Deadlines    📊 GPA Calculator    📚 Courses │
├─────────────────────────────────────────────────────────────┤
│ Day       Time           Course           Room    Lecturer  │
├─────────────────────────────────────────────────────────────┤
│ Monday    08:00-10:00    Calculus 1       A101    Dr. Budi  │
│ Monday    10:00-12:00    Discrete Math 1  B202    Prof. Siti│
│ Tuesday   08:00-10:00    Programming F1   Lab 3   Dr. Ani   │
└─────────────────────────────────────────────────────────────┘
```

### Deadlines Tab (Color-coded)
```
┌─────────────────────────────────────────────────────────────┐
│ Status      Due Date           Course           Title       │
├─────────────────────────────────────────────────────────────┤
│ ⚠ OVERDUE   2025-11-20 (Thu)   Calculus 1       Quiz 3    │
│ 🔔 2d       2025-11-25 (Tue)   Data Structures  Midterm    │
│ 📅 7d       2025-11-30 (Sun)   Linear Algebra   Assignment │
│ ✓ Done      2025-11-15 (Fri)   Programming F1   Lab Report │
└─────────────────────────────────────────────────────────────┘
```

### GPA Calculator (Official UI Scale)
```
┌─────────────────────────────────────────────────────────────┐
│ Cumulative GPA (IPK)          Semester 1 GPA    Sem 2 GPA  │
│ ┌─────────┐                   ┌─────────┐       ┌─────────┐ │
│ │  3.45   │                   │  3.60   │       │  3.30   │ │
│ │ Credits │                   │ Credits │       │ Credits │ │
│ │ 36 / 40 │                   │ 12 / 12 │       │ 12 / 12 │ │
│ └─────────┘                   └─────────┘       └─────────┘ │
├─────────────────────────────────────────────────────────────┤
│ Course              Sem  Credits  Score  Grade  Points Wt. │
│ Calculus 1           1      3       87.0   A      4.00  12.00│
│ Discrete Math 1      1      3       82.0   A-     3.70  11.10│
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Windows / Linux / macOS

### Install & Run
```bash
# Clone the repo
git clone https://github.com/5nackZ350/ui-campus-tool.git
cd ui-campus-tool

# Install dependencies
pip install -e .

# Run the app
ui-campus-tool
```

Or run directly without installing:
```bash
pip install textual rich python-dateutil
python -m ui_campus_tool
```

---

## ⌨️ Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Tab` / `Shift+Tab` | Switch tabs |
| `↑` `↓` | Navigate rows |
| `Ctrl+N` | Add new item (context-aware) |
| `Ctrl+E` | Edit / Toggle complete |
| `Ctrl+D` | Delete selected |
| `F1` | Show help |
| `Q` | Quit |

---

## 📖 UI Grading Scale (Official)

| Letter | Points | Score Range |
|--------|--------|-------------|
| **A**  | 4.00   | 85 – 100 |
| **A-** | 3.70   | 80 – 84 |
| **B+** | 3.30   | 75 – 79 |
| **B**  | 3.00   | 70 – 74 |
| **B-** | 2.70   | 65 – 69 |
| **C+** | 2.30   | 60 – 64 |
| **C**  | 2.00   | 55 – 59 |
| **D**  | 1.00   | 40 – 54 |
| **E**  | 0.00   | 0 – 39 |

> **IPK (GPA)** = Σ(Grade Points × Credits) / Σ Credits

---

## 📁 Data Storage

All data is saved automatically in the `data/` folder:
```
data/
├── courses.json      # Your courses & grades
├── deadlines.json    # Assignments & exams
└── schedule.json     # Weekly class schedule
```

You can back up or sync this folder across devices.

---

## 🛠️ Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Lint
ruff check src/
```

---

## 🗺️ Roadmap (v2 Ideas)

- [ ] Telegram bot for deadline reminders
- [ ] CSV export for grades/schedule
- [ ] KRL/Commuter Line schedule integration
- [ ] Canteen menu scraper
- [ ] Small GUI version (PySide6 / Tkinter)
- [ ] Cloud sync (Firebase / Supabase)

---

## 📄 License

MIT License — feel free to use, modify, and distribute.

---

## 👨‍💻 Author

**5nackZ350** — Universitas Indonesia Student

*Built because managing uni shouldn't require 5 different apps.*