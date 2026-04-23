```markdown
# 🎮 2048 Modern Edition - Pygame Version | نسخه پیگیم بازی ۲۰۴۸ مدرن

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://python.org)
[![Pygame](https://img.shields.io/badge/Pygame-2.6.1-green?logo=python)](https://www.pygame.org/)
[![SQLite](https://img.shields.io/badge/Database-SQLite3-lightgrey?logo=sqlite)](https://sqlite.org)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

<div dir="rtl">

یک نسخه مدرن، زیبا و پرامکانات از بازی کلاسیک ۲۰۴۸ ساخته شده با **پایتون** و **پای‌گیم**.  
این بازی دارای انیمیشن‌های روان، افکت‌های بصری جذاب، دیتابیس برای ذخیره‌سازی، تم‌های تیره و روشن، حالت چالش با تایمر و قابلیت برگشت به حرکت قبلی است.

</div>

A modern, beautiful, and feature-rich version of the classic 2048 puzzle game built with **Python** and **Pygame**.  
This game features smooth animations, stunning visual effects, SQLite database for saving, dark/light themes, challenge mode with timer, and undo functionality.

---

## ✨ Features | ویژگی‌ها

### 🎯 Core Gameplay | گیم‌پلی اصلی

<div dir="rtl">

- **مکانیک کلاسیک ۲۰۴۸** – حرکت و ادغام کاشی‌ها برای رسیدن به عدد هدف
- **سایزهای مختلف صفحه** – از ۳×۳ تا ۸×۸
- **هدف پویا** – عدد هدف بر اساس سایز صفحه تنظیم می‌شود (۳×۳: ۱۰۲۴، ۴×۴: ۲۰۴۸، ۵×۵: ۴۰۹۶، ...)

</div>

- **Classic 2048 mechanics** – Move and merge tiles to reach the target number
- **Multiple board sizes** – From 3×3 up to 8×8
- **Dynamic win target** – Target number adapts to board size (3×3: 1024, 4×4: 2048, 5×5: 4096, ...)

### ⏱️ Game Modes | حالت‌های بازی

<div dir="rtl">

- **کلاسیک** – بدون محدودیت زمانی، با آرامش بازی کنید
- **چالش** – در زمان مشخص شده به عدد هدف برسید (قابل تنظیم از ۱۵ تا ۶۰۰ ثانیه)

</div>

- **Classic** – No time limit, play at your own pace
- **Challenge** – Reach the target within the time limit (customizable from 15 to 600 seconds)

### ✨ Visual Effects & Animations | افکت‌های بصری و انیمیشن

<div dir="rtl">

- **انیمیشن حرکت اسلاید** – کاشی‌ها با نرمی به سمت مقصد حرکت می‌کنند
- **انیمیشن ظاهر شدن** – کاشی‌های جدید با افکت جهش (bounce) ظاهر می‌شوند
- **انیمیشن ادغام** – هنگام ترکیب کاشی‌ها، افکت پالس و ذرات رنگی
- **ذرات (Particle Effects)** – هنگام ادغام کاشی‌ها، ذرات رنگی پراکنده می‌شوند
- **افکت کلیک** – دکمه‌ها با انیمیشن فشرده شدن

</div>

- **Slide move animation** – Tiles move smoothly to their destination
- **Spawn animation** – New tiles appear with a bounce effect
- **Merge animation** – Pulse effect and colorful particles when tiles merge
- **Particle effects** – Colorful particles scatter when tiles merge
- **Click effect** – Buttons have a press animation

### 💾 Save & Load | ذخیره و بارگذاری

<div dir="rtl">

- ذخیره خودکار وضعیت بازی در **دیتابیس SQLite3**
- ادامه بازی از آخرین ذخیره‌سازی
- ذخیره و خروج با یک کلیک

</div>

- Persistent game state stored in **SQLite3 database**
- Continue your last saved game anytime
- Save and exit with one click

### ↩️ Undo Move | برگشت به حرکت قبل

<div dir="rtl">

- بازگشت به حرکت قبلی – برای جبران حرکت‌های اشتباه

</div>

- Revert your last move – perfect for fixing accidental swipes

### 🎨 Themes & UI | تم‌ها و رابط کاربری

<div dir="rtl">

- **تم تیره (Dark)** و **تم روشن (Light)**
- دکمه‌های مدرن با افکت hover
- طراحی مینیمال و زیبا
- پنل امتیازات در بالای صفحه

</div>

- **Dark** and **Light** themes
- Modern buttons with hover effects
- Minimalist and beautiful design
- Score panel at the top of the screen

---

## 📸 Screenshots | تصاویر

| Menu (منوی اصلی) | Game - Dark (بازی - تم تیره) | Game - Light (بازی - تم روشن) |
|-----------|---------------------|----------------------|
| ![Main Menu](screenshots/menu.png) | ![Game Dark](screenshots/game_dark.png) | ![Game Light](screenshots/game_light.png) |

| Settings (تنظیمات) | Challenge Mode (حالت چالش) | Merge Animation (انیمیشن ادغام) |
|--------------|-----------|---------------|
| ![Settings](screenshots/settings.png) | ![Challenge](screenshots/challenge.png) | ![Merge](screenshots/merge.png) |

> 📌 <span dir="rtl">لطفاً پس از اجرای بازی، از محیط آن اسکرین‌شات بگیرید و در پوشه `screenshots` قرار دهید.</span>  
> *Please take screenshots of your running game and place them in the `screenshots` folder.*

---

## 🛠️ Technologies | تکنولوژی‌ها

<div dir="rtl">

- **Python 3.8+** – زبان برنامه‌نویسی اصلی
- **Pygame 2.6.1** – کتابخانه گرافیکی برای ساخت بازی
- **SQLite3** – دیتابیس داخلی برای ذخیره وضعیت بازی و تنظیمات
- **JSON** – برای سریالایز کردن دیتای صفحه بازی

**نیاز به نصب کتابخانه جانبی:** فقط Pygame باید نصب شود.

</div>

- **Python 3.8+** – Main programming language
- **Pygame 2.6.1** – Graphics library for game development
- **SQLite3** – Embedded database for saving game state and settings
- **JSON** – For serializing board data

**External dependency:** Only Pygame needs to be installed.

---

## 📦 Installation | نصب و اجرا

### Prerequisites | پیش‌نیازها

<div dir="rtl">

- Python 3.8 یا بالاتر
- pip (مدیریت packages پایتون)

</div>

- Python 3.8 or higher
- pip (Python package manager)

### Steps | مراحل نصب

1. **Clone or download the project | دانلود یا کلون کردن پروژه**
   ```bash
   git clone https://github.com/armin-naeini/game_2048.git
   cd game_2048
   ```

2. **Install Pygame | نصب Pygame**
   ```bash
   pip install pygame
   ```

3. **Run the game | اجرای بازی**
   ```bash
   python main.py
   ```

> 💡 <span dir="rtl">**نکته:** فایل دیتابیس (`game_data.db`) به صورت خودکار در اولین اجرا ساخته می‌شود.</span>  
> **Note:** The database file (`game_data.db`) is automatically created on first run.

---

## 🎮 How to Play | نحوه بازی

### Controls | کنترل‌ها

| Key | کلید | Action | عملکرد |
|-----|------|--------|--------|
| ↑ (Up) | ↑ (بالا) | Move tiles up | حرکت کاشی‌ها به بالا |
| ↓ (Down) | ↓ (پایین) | Move tiles down | حرکت کاشی‌ها به پایین |
| ← (Left) | ← (چپ) | Move tiles left | حرکت کاشی‌ها به چپ |
| → (Right) | → (راست) | Move tiles right | حرکت کاشی‌ها به راست |

### Main Menu | منوی اصلی

| Button | دکمه | Action | عملکرد |
|--------|------|--------|--------|
| **New Game** | **شروع بازی جدید** | Start new game with custom settings | شروع بازی جدید با تنظیمات دلخواه |
| **Continue** | **ادامه بازی** | Resume saved game (if exists) | ادامه بازی ذخیره شده (در صورت وجود) |
| **Settings** | **تنظیمات** | Change theme and other settings | تغییر تم و سایر تنظیمات |
| **Exit** | **خروج** | Exit the game | خروج از بازی |

### Game Screen | صفحه بازی

| Button | دکمه | Action | عملکرد |
|--------|------|--------|--------|
| **Exit** | **خروج** | Return to menu (no auto-save) | بازگشت به منوی اصلی (بدون ذخیره خودکار) |
| **Save** | **ذخیره** | Save game and return to menu | ذخیره بازی و بازگشت به منو |
| **Undo** | **برگشت** | Revert last move | برگشت به حرکت قبلی |

### Challenge Mode | حالت چالش

<div dir="rtl">

- تایمر در بالای صفحه نمایش داده می‌شود
- با اتمام زمان، بازی تمام می‌شود
- زمان قابل تنظیم از ۱۵ تا ۶۰۰ ثانیه

</div>

- Timer is displayed at the top of the screen
- Game ends when time runs out
- Time can be set from 15 to 600 seconds

---

## 🎨 Themes | تم‌ها

### Dark Theme | تم تیره

<div dir="rtl">

- پس‌زمینه تیره، مناسب بازی در شب
- رنگ‌های ملایم برای چشم

</div>

- Dark background, perfect for night gaming
- Gentle colors for eye comfort

### Light Theme | تم روشن

<div dir="rtl">

- پس‌زمینه روشن، مناسب بازی در روز
- طراحی تمیز و مدرن

</div>

- Light background, suitable for daytime gaming
- Clean and modern design

<div dir="rtl">

برای تغییر تم، به **Settings** در منوی اصلی بروید.

</div>

To change the theme, go to **Settings** in the main menu.

---

## 🗂️ Project Structure | ساختار پروژه

```
2048-modern-pygame/
├── main.py              # Main application file | فایل اصلی برنامه
├── game_data.db         # Database (auto-created) | دیتابیس (ساخته می‌شود خودکار)
├── README.md            # This file | این فایل
├── LICENSE              # License file | فایل مجوز
└── version/             # Previous versions | ورژن های اولیه
    ├── 1.0.py
    ├── 2.0.py
    └── 3.0.py
```

---

## 🔧 Advanced Features | قابلیت‌های پیشرفته

### Save System | سیستم ذخیره‌سازی

<div dir="rtl">

- دیتابیس SQLite امکان ذخیره کامل وضعیت بازی را فراهم می‌کند
- اطلاعات ذخیره شده: صفحه بازی، امتیاز، سایز، حالت، زمان باقیمانده، بهترین امتیاز، تم

</div>

- SQLite database enables complete game state saving
- Stored information: board, score, size, mode, remaining time, best score, theme

### Animations | انیمیشن‌ها

<div dir="rtl">

- **Easing Function** برای حرکت نرم‌تر کاشی‌ها
- **Bounce Effect** برای ظاهر شدن کاشی‌های جدید
- **Particle System** برای افکت ادغام کاشی‌ها
- **Click Animation** برای دکمه‌ها

</div>

- **Easing Function** for smoother tile movement
- **Bounce Effect** for spawning new tiles
- **Particle System** for merge effects
- **Click Animation** for buttons

### Optimization | بهینه‌سازی

<div dir="rtl">

- نرخ فریم ثابت ۶۰ FPS
- مدیریت بهینه انیمیشن‌ها
- عدم مصرف بی‌رویه منابع

</div>

- Constant 60 FPS frame rate
- Optimized animation management
- Efficient resource usage

---

## 🤝 Contributing | مشارکت

<div dir="rtl">

اگر می‌خواهید در بهبود این پروژه مشارکت کنید:

1. Fork کنید
2. Branch جدید بسازید (`git checkout -b feature/AmazingFeature`)
3. Commit کنید (`git commit -m 'Add some AmazingFeature'`)
4. Push کنید (`git push origin feature/AmazingFeature`)
5. Pull Request ارسال کنید

### ایده‌های برای بهبود

- اضافه کردن حالت شبانه خودکار
- اضافه کردن موسیقی و افکت صوتی
- اضافه کردن آمار پیشرفته (نمودار امتیازات)
- اضافه کردن حالت چندنفره
- ساخت نسخه اجرایی (exe) برای ویندوز

</div>

If you'd like to improve this project:

1. Fork the repository
2. Create a new branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Ideas for improvement

- Auto dark/light theme based on system time
- Music and sound effects
- Advanced statistics (score charts)
- Multiplayer mode
- Build executable (exe) for Windows

---

## 📄 License | مجوز

<div dir="rtl">

این پروژه تحت مجوز **MIT** منتشر شده است – برای جزئیات به فایل [LICENSE](LICENSE) مراجعه کنید.

</div>

This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements | تقدیر و تشکر

<div dir="rtl">

- بازی اصلی ۲۰۴۸ ساخته [Gabriele Cirulli](https://github.com/gabrielecirulli/2048)
- کتابخانه Pygame و جامعه فوق‌العاده آن
- الهام از پیاده‌سازی‌های مختلف Tkinter و تبدیل به نسخه Pygame

</div>

- Original 2048 game by [Gabriele Cirulli](https://github.com/gabrielecirulli/2048)
- Pygame library and its amazing community
- Inspired by various Tkinter implementations and ported to Pygame

---

## 📞 Contact | ارتباط

<div dir="rtl">

- **سازنده:** آرمین نائینی
- **ایمیل:** arminneaini@gmail.com
- **گیت‌هاب:** [github.com/armin-naeini](https://github.com/armin-naeini)

</div>

- **Developer:** Armin Naeini
- **Email:** arminneaini@gmail.com
- **GitHub:** [github.com/armin-naeini](https://github.com/armin-naeini)

---

<div dir="rtl">

## 🎯 نکات پایانی

- برای اجرای بازی حتماً **pygame** نصب باشد
- فایل دیتابیس پس از اولین اجرا ساخته می‌شود
- در صورت پاک شدن فایل دیتابیس، تمام ذخیره‌ها حذف می‌شوند
- بازی با صفحه کلید (کلیدهای جهتی) کنترل می‌شود

</div>

## 🎯 Final Notes

- Make sure **pygame** is installed to run the game
- The database file is created after the first run
- If the database file is deleted, all saves will be lost
- The game is controlled with arrow keys

---

<div align="center">

⭐ **اگر از این پروژه خوشتان آمد، لطفاً به آن ستاره دهید!** ⭐  
**If you like this project, please give it a star on GitHub!**

</div>
```