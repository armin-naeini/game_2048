در ادامه یک فایل `README.md` کامل، حرفه‌ای و دوزبانه (انگلیسی و فارسی) برای پروژه بازی ۲۰۴۸ ارائه می‌شود. این فایل شامل بخش‌های استاندارد گیت‌هاب مانند توضیحات پروژه، ویژگی‌ها، نصب و اجرا، نحوه بازی، اسکرین‌شات (با جایگزین)، تکنولوژی‌ها و لایسنس است.

```markdown
# 🎮 2048 Modern Edition | نسخه مدرن بازی ۲۰۴۸

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://python.org)
[![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange)](https://docs.python.org/3/library/tkinter.html)
[![SQLite](https://img.shields.io/badge/Database-SQLite3-lightgrey?logo=sqlite)](https://sqlite.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

A modern, feature-rich implementation of the classic 2048 puzzle game built with Python and Tkinter.  
It includes smooth animations, multiple board sizes, challenge mode with countdown timer, undo, save/load via SQLite, and two beautiful themes (Dark/Light).  
<br/>

**نسخه‌ای مدرن و پرامکانات از بازی کلاسیک ۲۰۴۸ ساخته شده با پایتون و Tkinter.**  
**دارای انیمیشن‌های نرم، سایزهای مختلف صفحه، حالت چالش با تایمر، قابلیت برگشت به حرکت قبل، ذخیره و بازیابی با SQLite و دو تم زیبا (تیره/روشن).**

---

## 📑 Table of Contents | فهرست مطالب

- [✨ Features | ویژگی‌ها](#-features--ویژگی‌ها)
- [📸 Screenshots | تصاویر](#-screenshots--تصاویر)
- [🛠️ Technologies | تکنولوژی‌ها](#-technologies--تکنولوژی‌ها)
- [📦 Installation | نصب](#-installation--نصب)
- [🚀 How to Play | نحوه بازی](#-how-to-play--نحوه-بازی)
- [📁 Project Structure | ساختار پروژه](#-project-structure--ساختار-پروژه)
- [🤝 Contributing | مشارکت](#-contributing--مشارکت)
- [📄 License | مجوز](#-license--مجوز)
- [🙏 Acknowledgements | تقدیر](#-acknowledgements--تقدیر)

---

## ✨ Features | ویژگی‌ها

### 🌟 Core Gameplay | گیم‌پلی اصلی
- 🎯 **Classic 2048 mechanics** – swipe to merge tiles, reach the target number.
- 🔢 **No tile limit** – Game continues beyond 2048; win target adapts to board size (e.g., 1024 for 3×3, 2048 for 4×4, 4096 for 5×5, etc.).
- 📏 **Multiple board sizes** – Choose from 3×3 up to 8×8.

### ⏱️ Game Modes | حالت‌های بازی
- **Classic Mode** – Play at your own pace, no time pressure.
- **Challenge Mode** – Beat the board before the countdown timer runs out (customizable from 15 to 600 seconds).

### 💾 Save & Load | ذخیره و بارگذاری
- Persistent game state stored in **SQLite3** database.
- Continue your last saved game anytime from the main menu.
- Save and exit with one click.

### ↩️ Undo Move | برگشت به حرکت قبل
- Revert your **last move** (board and score) – perfect for fixing accidental swipes.

### 🎨 Themes & UI | تم و رابط کاربری
- **Dark** and **Light** themes, fully customizable and saved in settings.
- Smooth **tile animations** for movement and merging.
- Responsive board scaling – canvas remains fixed size, tiles and fonts adjust automatically for any board dimension.

### 📊 Score Tracking | ثبت امتیازات
- Current score and **personal best** displayed on the top bar.
- Best score is saved and persists between sessions.

---

## 📸 Screenshots | تصاویر

| Main Menu | Game Board (Dark) | Game Board (Light) |
|-----------|-------------------|---------------------|
| ![Main Menu](screenshots/main_menu.png) | ![Game Dark](screenshots/game_dark.png) | ![Game Light](screenshots/game_light.png) |

| Board Size 8×8 | Challenge Timer | Win Message |
|----------------|-----------------|-------------|
| ![8x8 Board](screenshots/board_8x8.png) | ![Timer](screenshots/timer.png) | ![Win](screenshots/win.png) |

> 📌 *Replace these placeholders with actual screenshots of your running application.*

---

## 🛠️ Technologies | تکنولوژی‌ها

- **Python 3.8+** – Core programming language.
- **Tkinter** – Built-in GUI library for cross-platform desktop interface.
- **SQLite3** – Lightweight, file-based database for saving game state and settings.
- **JSON** – Used internally for serializing board data before DB storage.

No external dependencies required – everything is part of Python's standard library.

---

## 📦 Installation | نصب

### Prerequisites | پیش‌نیازها
- Python 3.8 or higher installed on your system.  
  [Download Python](https://www.python.org/downloads/)

### Steps | مراحل

1. **Clone the repository**  
   ```bash
   git clone https://github.com/armin-naeini/2048-modern.git
   cd 2048-modern
   ```

2. **(Optional) Create a virtual environment**  
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Run the game**  
   ```bash
   python main.py
   ```

That's it! The game will launch the main menu.

---

## 🚀 How to Play | نحوه بازی

### Controls | کنترل‌ها
- Use **Arrow Keys** (↑ ↓ ← →) to move tiles in the corresponding direction.
- When two tiles with the same number collide, they merge into one with their sum.

### Menu Navigation | گشت‌وگذار در منو

1. **New Game** – Opens setup window to choose board size and mode.
2. **Continue** – Resumes your last saved game (appears only if a save exists).
3. **Settings** – Switch between Dark and Light theme.
4. **Exit** – Closes the application.

### In-Game Buttons | دکمه‌های داخل بازی

| Button | Action |
|--------|--------|
| **Exit** | Return to main menu (game state is **not** saved automatically) |
| **Save** | Save current progress to database and exit to main menu |
| **Undo** | Revert the last move (one step back only) |

### Challenge Mode Timer | تایمر حالت چالش
- Timer counts down from the selected duration.
- If it reaches zero, the game ends.
- Saving the game also stores remaining time, which will resume correctly when you continue.

### Win Condition | شرط پیروزی
- The win target depends on board size:
  - 3×3 → **1024**
  - 4×4 → **2048**
  - 5×5 → **4096**
  - 6×6 → **8192**
  - 7×7 → **16384**
  - 8×8 → **32768**
- Upon reaching the target, a congratulatory message appears, but you can keep playing to achieve even higher tiles!

---

## 📁 Project Structure | ساختار پروژه

```
2048-modern/
├── main.py                # Main application entry point
├── game_data.db           # SQLite database (created automatically on first run)
├── README.md              # This file
├── LICENSE                # MIT License
└── Version/               # Version
    ├── 1.0.py
    ├── 2.0.py
    ├── 3.0.py
    ├── README.md
    └── savegame.json     # For Version 3.0
```

The entire code is contained in `main.py` for simplicity. It is well-commented in both English and Persian.

---

## 🤝 Contributing | مشارکت

Contributions are welcome! If you'd like to improve the game, please follow these steps:

1. Fork the repository.
2. Create a new branch (`git checkout -b feature/AmazingFeature`).
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

Please ensure your code follows PEP 8 style guidelines and includes appropriate comments.

---

## 📄 License | مجوز

This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements | تقدیر

- Original 2048 game created by [Gabriele Cirulli](https://github.com/gabrielecirulli/2048).
- Inspired by numerous Tkinter implementations and the desire for a clean, modern desktop version.
- Special thanks to the Python and Tkinter communities for excellent documentation.

---

<div dir="rtl">

## 🙏 تقدیر و تشکر

- بازی اصلی ۲۰۴۸ ساخته [Gabriele Cirulli](https://github.com/gabrielecirulli/2048).
- این پروژه با الهام از پیاده‌سازی‌های مختلف Tkinter و با هدف ایجاد یک نسخه دسکتاپ تمیز و مدرن ساخته شده است.
- سپاس از جامعه پایتون و Tkinter برای مستندات عالی.

</div>

---

⭐ **If you like this project, please give it a star on GitHub!** ⭐  
**اگر این پروژه را دوست داشتید، لطفاً در گیت‌هاب به آن ستاره بدهید!**

```