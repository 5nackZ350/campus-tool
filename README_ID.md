# 🎓 UI Campus Tool

> Alat terminal modern untuk mahasiswa **Universitas Indonesia** — kelola jadwal kuliah, lacak deadline, dan hitung IPK dengan skala penilaian resmi UI.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![UI](https://img.shields.io/badge/Universitas-Indonesia-yellow.svg)](https://ui.ac.id)

---

## ✨ Fitur

| Fitur | Deskripsi |
|-------|-----------|
| 📅 **Jadwal Kuliah** | Tampilan mingguan dengan urutan hari/jam, info ruang & dosen |
| 🔔 **Pelacak Deadline** | Warna berdasarkan urgensi (lewat → sebentar lagi → akan datang), tandai selesai |
| 📊 **Kalkulator IPK** | **Skala penilaian resmi UI** (A=4.00, A-=3.70, B+=3.30, dst.) — per semester & kumulatif |
| 📚 **Manajemen Mata Kuliah** | Tambah/edit/hapus MK dengan SKS & semester |
| 💾 **Auto-save** | Semua data tersimpan otomatis di JSON lokal |
| ⌨️ **Keyboard-driven** | Shortcut untuk power user (Ctrl+N/E/D, navigasi Tab) |

---

## 🎨 Tangkapan Layar

### Tab Jadwal
```
┌─────────────────────────────────────────────────────────────┐
│ 📅 Schedule    🔔 Deadlines    📊 GPA Calculator    📚 Courses │
├─────────────────────────────────────────────────────────────┤
│ Day       Time           Course           Room    Lecturer  │
├─────────────────────────────────────────────────────────────┤
│ Monday    08:00-10:00    Kalkulus 1       A101    Dr. Budi  │
│ Monday    10:00-12:00    Matematika Diskrit 1 B202  Prof. Siti│
│ Tuesday   08:00-10:00    Prog. Dasar 1    Lab 3   Dr. Ani   │
└─────────────────────────────────────────────────────────────┘
```

### Tab Deadline (Berwarna)
```
┌─────────────────────────────────────────────────────────────┐
│ Status      Due Date           Course           Title       │
├─────────────────────────────────────────────────────────────┤
│ ⚠ OVERDUE   2025-11-20 (Thu)   Kalkulus 1       Quiz 3    │
│ 🔔 2d       2025-11-25 (Tue)   Strukdat         Midterm    │
│ 📅 7d       2025-11-30 (Sun)   Aljabar Linear   Tugas      │
│ ✓ Done      2025-11-15 (Fri)   Prog. Dasar 1    Lab Report │
└─────────────────────────────────────────────────────────────┘
```

### Kalkulator IPK (Skala Resmi UI)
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
│ Kalkulus 1           1      3       87.0   A      4.00  12.00│
│ Mat. Diskrit 1       1      3       82.0   A-     3.70  11.10│
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Memulai Cepat

### Prasyarat
- Python 3.10+
- Windows / Linux / macOS

### Instal & Jalankan
```bash
# Clone repositori
git clone https://github.com/5nackZ350/ui-campus-tool.git
cd ui-campus-tool

# Install dependensi
pip install -e .

# Jalankan aplikasi
ui-campus-tool
```

Atau jalankan langsung tanpa install:
```bash
pip install textual rich python-dateutil
python -m ui_campus_tool
```

---

## ⌨️ Shortcut Keyboard

| Tombol | Aksi |
|--------|------|
| `Tab` / `Shift+Tab` | Ganti tab |
| `↑` `↓` | Navigasi baris |
| `Ctrl+N` | Tambah item baru (kontekstual) |
| `Ctrl+E` | Edit / Toggle selesai |
| `Ctrl+D` | Hapus yang dipilih |
| `F1` | Tampilkan bantuan |
| `Q` | Keluar |

---

## 📖 Skala Penilaian UI (Resmi)

| Huruf | Bobot | Rentang Nilai |
|-------|-------|---------------|
| **A**  | 4.00  | 85 – 100 |
| **A-** | 3.70  | 80 – 84 |
| **B+** | 3.30  | 75 – 79 |
| **B**  | 3.00  | 70 – 74 |
| **B-** | 2.70  | 65 – 69 |
| **C+** | 2.30  | 60 – 64 |
| **C**  | 2.00  | 55 – 59 |
| **D**  | 1.00  | 40 – 54 |
| **E**  | 0.00  | 0 – 39 |

> **IPK** = Σ(Bobot × SKS) / Σ SKS

---

## 📁 Penyimpanan Data

Semua data tersimpan otomatis di folder `data/`:
```
data/
├── courses.json      # Mata kuliah & nilai
├── deadlines.json    # Tugas & ujian
└── schedule.json     # Jadwal kuliah mingguan
```

Folder ini bisa di-backup atau disinkronkan ke perangkat lain.

---

## 🛠️ Pengembangan

```bash
# Install dependensi dev
pip install -e ".[dev]"

# Jalankan test
pytest

# Lint
ruff check src/
```

---

## 🗺️ Rencana (v2)

- [ ] Bot Telegram untuk reminder deadline
- [ ] Ekspor CSV untuk nilai/jadwal
- [ ] Integrasi jadwal KRL/Commuter Line
- [ ] Scraper menu kantin
- [ ] Versi GUI kecil (PySide6 / Tkinter)
- [ ] Cloud sync (Firebase / Supabase)

---

## 📄 Lisensi

MIT License — bebas digunakan, dimodifikasi, dan didistribusikan.

---

## 👨‍💻 Penulis

**5nackZ350** — Mahasiswa Universitas Indonesia

*Dibangun karena mengelola kuliah tidak harus pakai 5 aplikasi berbeda.*