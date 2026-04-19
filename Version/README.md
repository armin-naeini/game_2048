```markdown
# 📂 Game Versions | نسخه‌های بازی

This folder contains three historical versions of the 2048 game, showcasing the evolution from a basic implementation to a fully-featured modern edition.  
این پوشه شامل سه نسخه  از بازی ۲۰۴۸ است که روند تکامل از یک پیاده‌سازی ساده تا نسخه مدرن و کامل را نشان می‌دهد.

---

## 📌 Version 1.0 – Classic Minimal
**File:** `1.0.py`

🔹 **Features | ویژگی‌ها:**
- Basic 2048 mechanics with arrow key controls.
- Simple grid built with `tk.Frame` and `tk.Label`.
- Fixed 4×4 board (adjustable via code only).
- Classic beige/original color scheme.
- Game over detection and popup.

🔸 **English:**  
A straightforward, minimal implementation of 2048. Good for understanding the core game logic without extra features.

🔸 **فارسی:**  
پیاده‌سازی ساده و مینیمال بازی ۲۰۴۸. مناسب برای درک منطق اصلی بازی بدون امکانات اضافه.

---

## 📌 Version 2.0 – Modern UI & Animations
**File:** `2.0.py`

🔹 **Features | ویژگی‌ها:**
- Dark modern theme with vibrant tile colors.
- Smooth slide and pulse animations using threading.
- Start menu to select board size (3×3 to 8×8).
- No game‑over limits (play beyond 2048).
- Score tracking.

🔸 **English:**  
Introduces a polished dark interface and visual feedback. The start menu and size selection make the game more flexible and user‑friendly.

🔸 **فارسی:**  
رابط کاربری تیره و مدرن همراه با انیمیشن‌های حرکتی و ضربه‌ای. منوی شروع و انتخاب اندازه صفحه، بازی را انعطاف‌پذیرتر و کاربرپسندتر کرده است.

---

## 📌 Version 3.0 – Full-Featured with Save/Load & Themes
**File:** `3.0.py`

🔹 **Features | ویژگی‌ها:**
- **Dark / Light theme** toggle (persistent in JSON).
- **Classic & Challenge modes** (countdown timer).
- **Save / Load** game state via JSON file.
- Undo move (in the final integrated version) – *Note: this version contains the base for it*.
- Animated tile transitions.
- Board size selection and custom challenge duration.

🔸 **English:**  
The most advanced version among the three. It lays the groundwork for the final project with themes, game modes, and persistent saves. The final application (outside this folder) builds upon this version with SQLite database, proper undo, and a refined menu system.

🔸 **فارسی:**  
پیشرفته‌ترین نسخه در بین این سه نسخه. پایه‌های تم روشن/تیره، حالت‌های کلاسیک و چالش (تایمر دار)، و ذخیره/بارگذاری در آن پیاده‌سازی شده است. نسخه نهایی پروژه (خارج از این پوشه) با افزودن پایگاه داده SQLite، قابلیت برگشت به حرکت قبل و منوی کامل‌تر بر اساس همین نسخه ساخته شده است.

---

## 🧪 How to Run | نحوه اجرا

1. Ensure Python 3 is installed.
2. Navigate to the `versions` folder.
3. Run the desired version:
   ```bash
   python 1.0.py
   ```
   (Adjust filename as saved.)

---

## 📈 Evolution Summary | خلاصه روند تکامل

| Version | GUI Style | Animations | Board Size | Save/Load | Themes | Timer Mode |
|---------|-----------|------------|------------|-----------|--------|------------|
| 1.0     | Classic   | ❌         | Fixed (4)  | ❌        | ❌     | ❌         |
| 2.0     | Modern Dark | ✅ (Slide/Pulse) | 3–8      | ❌        | ❌     | ❌         |
| 3.0     | Dark/Light | ✅ (Frame‑based) | 3–8      | ✅ (JSON) | ✅     | ✅         |

The final project (`main.py` in root) further improves persistence (SQLite), adds a proper main menu with continue option, undo stack, and a fully responsive canvas.

پروژه نهایی (`main.py` در ریشه) با ذخیره‌سازی در SQLite، منوی اصلی کامل با گزینه ادامه بازی، پشته برگشت به حرکت قبل و بوم نقاشی واکنش‌گرا تکمیل شده است.
```