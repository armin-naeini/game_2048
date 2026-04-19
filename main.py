"""
2048 Modern Edition - Tkinter Implementation
with SQLite save/load, smooth animations, undo, themes, and challenge mode.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random
import sqlite3
import os
import time
import json

# ---------------------------- Database Manager ----------------------------
DB_PATH = "game_data.db"


class DatabaseManager:
    """Handles all SQLite operations for saving games and settings."""

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Create tables if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        # Table for saved game state (only one active save at a time)
        c.execute('''CREATE TABLE IF NOT EXISTS game_save
        (
            id
            INTEGER
            PRIMARY
            KEY
            CHECK
                     (
            id =
            1
                     ),
            board TEXT NOT NULL,
            score INTEGER DEFAULT 0,
            size INTEGER DEFAULT 4,
            mode TEXT DEFAULT 'classic',
            time_left INTEGER DEFAULT 0,
            best_score INTEGER DEFAULT 0,
            win_target INTEGER DEFAULT 2048,
            theme TEXT DEFAULT 'dark'
            )''')
        # Table for settings (theme, etc.)
        c.execute('''CREATE TABLE IF NOT EXISTS settings
                     (
                         key
                         TEXT
                         PRIMARY
                         KEY,
                         value
                         TEXT
                     )''')
        # Initialize default theme if not set
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('theme', 'dark')")
        conn.commit()
        conn.close()

    def save_game(self, board, score, size, mode, time_left, best_score, win_target, theme):
        """Save current game state (overwrites previous)."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        board_json = json.dumps(board)
        c.execute('''INSERT OR REPLACE INTO game_save 
                     (id, board, score, size, mode, time_left, best_score, win_target, theme)
                     VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (board_json, score, size, mode, time_left, best_score, win_target, theme))
        conn.commit()
        conn.close()

    def load_game(self):
        """Load saved game state. Returns dict or None if no save."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT board, score, size, mode, time_left, best_score, win_target, theme FROM game_save WHERE id=1")
        row = c.fetchone()
        conn.close()
        if row:
            return {
                'board': json.loads(row[0]),
                'score': row[1],
                'size': row[2],
                'mode': row[3],
                'time_left': row[4],
                'best_score': row[5],
                'win_target': row[6],
                'theme': row[7]
            }
        return None

    def has_save(self):
        """Check if a saved game exists."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT 1 FROM game_save WHERE id=1")
        exists = c.fetchone() is not None
        conn.close()
        return exists

    def delete_save(self):
        """Delete the saved game (e.g., after winning or user chooses new game)."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("DELETE FROM game_save WHERE id=1")
        conn.commit()
        conn.close()

    def get_setting(self, key, default=None):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT value FROM settings WHERE key=?", (key,))
        row = c.fetchone()
        conn.close()
        return row[0] if row else default

    def set_setting(self, key, value):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
        conn.commit()
        conn.close()


# ---------------------------- Theme Definitions ----------------------------
THEMES = {
    "dark": {
        "bg": "#2b2d42",
        "panel": "#1f2235",
        "empty_cell": "#3a3d55",
        "text": "#e9edf1",
        "muted": "#b7bcc6",
        "accent": "#4cc9f0",
        "accent2": "#7f5af0",
        "tile_font": "Calibri",
        "button_bg": "#3a3d55",
        "button_fg": "#ffffff"
    },
    "light": {
        "bg": "#f6f7fb",
        "panel": "#ffffff",
        "empty_cell": "#e9ecf6",
        "text": "#1b1f2a",
        "muted": "#5b6475",
        "accent": "#3a86ff",
        "accent2": "#8338ec",
        "tile_font": "Calibri",
        "button_bg": "#e0e4f0",
        "button_fg": "#1b1f2a"
    }
}

# Tile colors for values (background, foreground)
TILE_STYLES = {
    2: ("#8ecae6", "#1b1f2a"),
    4: ("#219ebc", "white"),
    8: ("#ffb703", "#1b1f2a"),
    16: ("#fb8500", "white"),
    32: ("#ff006e", "white"),
    64: ("#d90429", "white"),
    128: ("#a29bfe", "#1b1f2a"),
    256: ("#6c5ce7", "white"),
    512: ("#00b4d8", "white"),
    1024: ("#0077b6", "white"),
    2048: ("#03045e", "white"),
    4096: ("#023e8a", "white"),
    8192: ("#003566", "white"),
    16384: ("#001d3d", "white"),
    32768: ("#000814", "white"),
    65536: ("#000000", "white"),
}
DEFAULT_TILE_STYLE = ("#4cc9f0", "white")

# Win targets based on board size
WIN_TARGETS = {
    3: 1024,
    4: 2048,
    5: 4096,
    6: 8192,
    7: 16384,
    8: 32768
}


# ---------------------------- Helper Functions ----------------------------
def board_has_moves(board):
    """Check if any move is possible."""
    size = len(board)
    if any(0 in row for row in board):
        return True
    for r in range(size):
        for c in range(size - 1):
            if board[r][c] == board[r][c + 1]:
                return True
    for c in range(size):
        for r in range(size - 1):
            if board[r][c] == board[r + 1][c]:
                return True
    return False


# ---------------------------- Main Menu Window ----------------------------
class MainMenu:
    """The initial window with New Game, Continue, Settings, Exit."""

    def __init__(self, root):
        self.root = root
        self.root.title("2048 Modern - Menu")
        self.root.geometry("450x450")
        self.root.resizable(False, False)

        self.db = DatabaseManager()
        self.theme_name = self.db.get_setting('theme', 'dark')
        self.theme = THEMES[self.theme_name]
        self._apply_theme()
        self._build_ui()

    def _apply_theme(self):
        self.root.configure(bg=self.theme["bg"])

    def _build_ui(self):
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()

        main_frame = tk.Frame(self.root, bg=self.theme["panel"], padx=30, pady=30)
        main_frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Title
        title = tk.Label(main_frame, text="2048 Modern", font=(self.theme["tile_font"], 28, "bold"),
                         bg=self.theme["panel"], fg=self.theme["text"])
        title.pack(pady=(0, 30))

        # Buttons
        btn_style = {
            "font": (self.theme["tile_font"], 14, "bold"),
            "bg": self.theme["button_bg"],
            "fg": self.theme["button_fg"],
            "activebackground": self.theme["accent"],
            "relief": "flat",
            "width": 20,
            "height": 2,
            "bd": 0,
            "highlightthickness": 0
        }

        tk.Button(main_frame, text="شروع بازی جدید", command=self.new_game, **btn_style).pack(pady=8)

        # Continue button - only show if save exists
        self.continue_btn = tk.Button(main_frame, text="ادامه بازی قبلی", command=self.continue_game, **btn_style)
        if self.db.has_save():
            self.continue_btn.pack(pady=8)

        tk.Button(main_frame, text="تنظیمات", command=self.open_settings, **btn_style).pack(pady=8)
        # tk.Button(main_frame, text="خروج", command=self.root.quit, **btn_style).pack(pady=8)
        tk.Button(main_frame, text="خروج", command=self.root.destroy, **btn_style).pack(pady=8)

    def new_game(self):
        """Open game setup window and close this menu."""
        self.root.destroy()
        setup_root = tk.Tk()
        GameSetup(setup_root)
        setup_root.mainloop()

    def continue_game(self):
        """Load saved game and start directly."""
        save_data = self.db.load_game()
        if not save_data:
            messagebox.showerror("خطا", "فایل ذخیره‌ای یافت نشد.")
            return
        self.root.destroy()
        game_root = tk.Tk()
        game = GameBoard(game_root,
                         size=save_data['size'],
                         mode=save_data['mode'],
                         theme_name=save_data['theme'],
                         challenge_seconds=save_data.get('time_left', 120),
                         continue_data=save_data)
        game_root.mainloop()

    def open_settings(self):
        """Open a simple settings dialog to change theme."""
        settings_win = tk.Toplevel(self.root)
        settings_win.title("تنظیمات")
        settings_win.geometry("300x200")
        settings_win.resizable(False, False)
        settings_win.configure(bg=self.theme["panel"])

        tk.Label(settings_win, text="انتخاب تم", font=(self.theme["tile_font"], 14, "bold"),
                 bg=self.theme["panel"], fg=self.theme["text"]).pack(pady=20)

        theme_var = tk.StringVar(value=self.theme_name)

        def set_theme():
            new_theme = theme_var.get()
            self.db.set_setting('theme', new_theme)
            self.theme_name = new_theme
            self.theme = THEMES[new_theme]
            self._apply_theme()
            self._build_ui()  # Rebuild main menu with new theme
            settings_win.destroy()

        rb1 = tk.Radiobutton(settings_win, text="تیره", variable=theme_var, value="dark",
                             bg=self.theme["panel"], fg=self.theme["text"], selectcolor=self.theme["panel"],
                             font=(self.theme["tile_font"], 12))
        rb1.pack(anchor="w", padx=50)
        rb2 = tk.Radiobutton(settings_win, text="روشن", variable=theme_var, value="light",
                             bg=self.theme["panel"], fg=self.theme["text"], selectcolor=self.theme["panel"],
                             font=(self.theme["tile_font"], 12))
        rb2.pack(anchor="w", padx=50)

        tk.Button(settings_win, text="ذخیره", command=set_theme,
                  bg=self.theme["accent"], fg="black", font=(self.theme["tile_font"], 12, "bold"),
                  relief="flat", padx=20, pady=5).pack(pady=20)


# ---------------------------- Game Setup Window ----------------------------
class GameSetup:
    """Window to choose board size and game mode before starting."""

    def __init__(self, root):
        self.root = root
        self.root.title("تنظیمات بازی جدید")
        self.root.geometry("500x500")
        self.root.resizable(False, False)

        self.db = DatabaseManager()
        self.theme_name = self.db.get_setting('theme', 'dark')
        self.theme = THEMES[self.theme_name]
        self._apply_theme()
        self._build_ui()

    def _apply_theme(self):
        self.root.configure(bg=self.theme["bg"])

    def _build_ui(self):
        main_frame = tk.Frame(self.root, bg=self.theme["panel"], padx=30, pady=30)
        main_frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Title
        tk.Label(main_frame, text="بازی جدید", font=(self.theme["tile_font"], 22, "bold"),
                 bg=self.theme["panel"], fg=self.theme["text"]).pack(pady=(0, 20))

        # Board size selection
        size_frame = tk.Frame(main_frame, bg=self.theme["panel"])
        size_frame.pack(pady=10, fill="x")
        tk.Label(size_frame, text="اندازه صفحه:", font=(self.theme["tile_font"], 14),
                 bg=self.theme["panel"], fg=self.theme["text"]).pack(side="left", padx=(0, 20))

        self.size_var = tk.IntVar(value=4)
        size_spin = tk.Spinbox(size_frame, from_=3, to=8, textvariable=self.size_var,
                               width=5, font=(self.theme["tile_font"], 14),
                               bg=self.theme["button_bg"], fg=self.theme["button_fg"],
                               buttonbackground=self.theme["accent"], relief="flat")
        size_spin.pack(side="left")

        # Mode selection
        mode_frame = tk.Frame(main_frame, bg=self.theme["panel"])
        mode_frame.pack(pady=15, fill="x")
        tk.Label(mode_frame, text="حالت بازی:", font=(self.theme["tile_font"], 14),
                 bg=self.theme["panel"], fg=self.theme["text"]).pack(side="left", padx=(0, 20))

        self.mode_var = tk.StringVar(value="classic")
        rb_classic = tk.Radiobutton(mode_frame, text="کلاسیک", variable=self.mode_var, value="classic",
                                    bg=self.theme["panel"], fg=self.theme["text"], selectcolor=self.theme["panel"],
                                    font=(self.theme["tile_font"], 12), command=self._toggle_time_frame)
        rb_classic.pack(side="left", padx=10)
        rb_timed = tk.Radiobutton(mode_frame, text="زمان‌دار", variable=self.mode_var, value="challenge",
                                  bg=self.theme["panel"], fg=self.theme["text"], selectcolor=self.theme["panel"],
                                  font=(self.theme["tile_font"], 12), command=self._toggle_time_frame)
        rb_timed.pack(side="left", padx=10)

        # Time selection frame
        self.time_frame = tk.Frame(main_frame, bg=self.theme["panel"])
        self.time_frame.pack(pady=10, fill="x")
        tk.Label(self.time_frame, text="زمان (ثانیه):", font=(self.theme["tile_font"], 14),
                 bg=self.theme["panel"], fg=self.theme["text"]).pack(side="left", padx=(0, 20))
        self.time_var = tk.IntVar(value=120)
        time_spin = tk.Spinbox(self.time_frame, from_=15, to=600, textvariable=self.time_var,
                               width=5, font=(self.theme["tile_font"], 14),
                               bg=self.theme["button_bg"], fg=self.theme["button_fg"],
                               buttonbackground=self.theme["accent"], relief="flat")
        time_spin.pack(side="left")
        self.time_frame.pack_forget()  # در ابتدا مخفی

        # دکمه شروع – به عنوان attribute ذخیره می‌شود
        self.start_button = tk.Button(main_frame, text="شروع بازی", command=self.start_game,
                                      bg=self.theme["accent"], fg="black", font=(self.theme["tile_font"], 16, "bold"),
                                      relief="flat", padx=30, pady=10)
        self.start_button.pack(pady=30)

        # دکمه بازگشت
        tk.Button(main_frame, text="بازگشت", command=self.go_back,
                  bg=self.theme["muted"], fg="black", font=(self.theme["tile_font"], 12),
                  relief="flat", padx=20, pady=5).pack()

        # تنظیم وضعیت اولیه time_frame بر اساس حالت انتخاب‌شده
        self._toggle_time_frame()

    def _toggle_time_frame(self):
        if self.mode_var.get() == "challenge":
            self.time_frame.pack(pady=10, fill="x", before=self.start_button)
        else:
            self.time_frame.pack_forget()

    def go_back(self):
        self.root.destroy()
        menu_root = tk.Tk()
        MainMenu(menu_root)
        menu_root.mainloop()

    def start_game(self):
        size = self.size_var.get()
        mode = self.mode_var.get()
        challenge_seconds = self.time_var.get() if mode == "challenge" else 0
        self.root.destroy()
        game_root = tk.Tk()
        GameBoard(game_root, size=size, mode=mode, theme_name=self.theme_name, challenge_seconds=challenge_seconds)
        game_root.mainloop()


# ---------------------------- Game Board Window ----------------------------
class GameBoard:
    """Main game window with board, animations, and controls."""

    def __init__(self, root, size=4, mode="classic", theme_name="dark", challenge_seconds=120, continue_data=None):
        self.root = root
        self.size = size
        self.mode = mode
        self.theme_name = theme_name
        self.theme = THEMES[theme_name]
        self.challenge_seconds = challenge_seconds
        self.win_target = WIN_TARGETS.get(size, 2048)

        self.db = DatabaseManager()

        # Game state
        self.board = [[0] * size for _ in range(size)]
        self.score = 0
        self.best_score = 0
        self.game_over_flag = False
        self.win_achieved = False

        # Undo stack (stores previous state: board, score)
        self.undo_stack = []

        # Challenge timer
        self.start_time = None
        self.time_left = challenge_seconds
        self.timer_after_id = None

        # Animation control
        self.animating = False

        # Load continue data if provided
        if continue_data:
            self._load_continue_data(continue_data)

        self._setup_ui()

        if not continue_data:
            self._new_game()
        else:
            self.update_ui()
            if self.mode == "challenge" and not self.game_over_flag:
                self._resume_timer()

    def _load_continue_data(self, data):
        self.board = data['board']
        self.score = data['score']
        self.best_score = data.get('best_score', 0)
        self.time_left = data.get('time_left', self.challenge_seconds)
        # Ensure board size matches
        if len(self.board) != self.size:
            # Resize if needed (should not happen if same size)
            pass

    def _setup_ui(self):
        self.root.title("2048 Modern")
        self.root.configure(bg=self.theme["bg"])
        self.root.bind("<KeyPress>", self._key_handler)
        self.root.focus_set()

        # Top bar (Exit, Save, Undo)
        self.top_bar = tk.Frame(self.root, bg=self.theme["panel"])
        self.top_bar.pack(fill="x", padx=12, pady=10)

        btn_style = {
            "font": (self.theme["tile_font"], 11, "bold"),
            "bg": self.theme["button_bg"],
            "fg": self.theme["button_fg"],
            "activebackground": self.theme["accent"],
            "relief": "flat",
            "padx": 12,
            "pady": 5,
            "bd": 0
        }

        tk.Button(self.top_bar, text="خروج", command=self.exit_to_menu, **btn_style).pack(side="left", padx=5)
        tk.Button(self.top_bar, text="ذخیره", command=self.save_and_exit, **btn_style).pack(side="left", padx=5)
        tk.Button(self.top_bar, text="برگشت", command=self.undo_move, **btn_style).pack(side="left", padx=5)

        # Score and best score display
        score_frame = tk.Frame(self.top_bar, bg=self.theme["panel"])
        score_frame.pack(side="right", padx=10)

        self.score_label = tk.Label(score_frame, text=f"امتیاز: {self.score}",
                                    font=(self.theme["tile_font"], 14, "bold"),
                                    bg=self.theme["panel"], fg=self.theme["text"])
        self.score_label.pack(side="left", padx=15)

        self.best_label = tk.Label(score_frame, text=f"بهترین: {self.best_score}",
                                   font=(self.theme["tile_font"], 14, "bold"),
                                   bg=self.theme["panel"], fg=self.theme["accent"])
        self.best_label.pack(side="left")

        # Info bar (mode, timer)
        self.info_bar = tk.Frame(self.root, bg=self.theme["panel"])
        self.info_bar.pack(fill="x", padx=12, pady=(0, 10))

        mode_text = "کلاسیک" if self.mode == "classic" else "زمان‌دار"
        self.mode_label = tk.Label(self.info_bar, text=f"حالت: {mode_text}",
                                   font=(self.theme["tile_font"], 12),
                                   bg=self.theme["panel"], fg=self.theme["muted"])
        self.mode_label.pack(side="left", padx=10)

        self.timer_label = tk.Label(self.info_bar, text="",
                                    font=(self.theme["tile_font"], 12, "bold"),
                                    bg=self.theme["panel"], fg=self.theme["accent2"])
        self.timer_label.pack(side="right", padx=10)
        if self.mode == "challenge":
            self._update_timer_display()

        # Board canvas
        self.cell_size = 100
        self.board_width = self.size * self.cell_size
        self.board_height = self.size * self.cell_size
        self.canvas = tk.Canvas(self.root, width=self.board_width, height=self.board_height,
                                bg=self.theme["bg"], highlightthickness=0)
        self.canvas.pack(padx=20, pady=20)

        self._draw_grid()

    def _draw_grid(self):
        """Draw empty grid lines and prepare tile references."""
        self.tiles = {}  # (r,c) -> canvas object ids (rectangle, text)
        self.canvas.delete("all")
        for r in range(self.size):
            for c in range(self.size):
                x1 = c * self.cell_size + 5
                y1 = r * self.cell_size + 5
                x2 = x1 + self.cell_size - 10
                y2 = y1 + self.cell_size - 10
                rect = self.canvas.create_rectangle(x1, y1, x2, y2,
                                                    fill=self.theme["empty_cell"],
                                                    outline="", width=0)
                text = self.canvas.create_text(x1 + (self.cell_size - 10) / 2,
                                               y1 + (self.cell_size - 10) / 2,
                                               text="", font=(self.theme["tile_font"], 28, "bold"),
                                               fill=self.theme["text"])
                self.tiles[(r, c)] = (rect, text)

    def _new_game(self):
        """Initialize a new game board."""
        self.board = [[0] * self.size for _ in range(self.size)]
        self.score = 0
        self.game_over_flag = False
        self.win_achieved = False
        self.undo_stack.clear()

        # Load best score from DB for this size/mode maybe, but keep simple global best
        save = self.db.load_game()
        if save:
            self.best_score = max(self.best_score, save.get('best_score', 0))
        else:
            self.best_score = 0

        self._spawn_tile()
        self._spawn_tile()
        self.update_ui()

        if self.mode == "challenge":
            self._start_timer()

    def _start_timer(self):
        self.start_time = time.time()
        self.time_left = self.challenge_seconds
        self._tick_timer()

    def _resume_timer(self):
        self.start_time = time.time() - (self.challenge_seconds - self.time_left)
        self._tick_timer()

    def _tick_timer(self):
        if self.game_over_flag or self.mode != "challenge":
            return
        elapsed = time.time() - self.start_time
        self.time_left = max(0, int(self.challenge_seconds - elapsed))
        self._update_timer_display()
        if self.time_left <= 0:
            self.game_over("زمان به پایان رسید!")
            return
        self.timer_after_id = self.root.after(200, self._tick_timer)

    def _update_timer_display(self):
        m = self.time_left // 60
        s = self.time_left % 60
        self.timer_label.config(text=f"زمان: {m:02d}:{s:02d}")

    def _spawn_tile(self):
        empties = [(r, c) for r in range(self.size) for c in range(self.size) if self.board[r][c] == 0]
        if not empties:
            return
        r, c = random.choice(empties)
        self.board[r][c] = random.choice([2, 2, 2, 4])

    def update_ui(self):
        """Update canvas tiles and labels."""
        self.score_label.config(text=f"امتیاز: {self.score}")
        if self.score > self.best_score:
            self.best_score = self.score
            self.best_label.config(text=f"بهترین: {self.best_score}")
        else:
            self.best_label.config(text=f"بهترین: {self.best_score}")

        for r in range(self.size):
            for c in range(self.size):
                val = self.board[r][c]
                rect, text = self.tiles[(r, c)]
                if val == 0:
                    self.canvas.itemconfig(rect, fill=self.theme["empty_cell"])
                    self.canvas.itemconfig(text, text="")
                else:
                    bg, fg = TILE_STYLES.get(val, DEFAULT_TILE_STYLE)
                    self.canvas.itemconfig(rect, fill=bg)
                    self.canvas.itemconfig(text, text=str(val), fill=fg)

    def _key_handler(self, event):
        if self.animating or self.game_over_flag:
            return
        key = event.keysym
        if key in ("Up", "Down", "Left", "Right"):
            direction = key.lower()
            self._attempt_move(direction)

    def _attempt_move(self, direction):
        # Save state for undo
        self.undo_stack.append(([row[:] for row in self.board], self.score))
        if len(self.undo_stack) > 1:
            self.undo_stack.pop(0)  # Keep only one previous state

        old_board = [row[:] for row in self.board]
        new_board, gained = self._move_board(old_board, direction)
        if new_board == old_board:
            self.undo_stack.pop()  # No move, discard undo
            return

        self.board = new_board
        self.score += gained

        self._spawn_tile()

        # Animate transition
        self.animating = True
        self._animate_transition(old_board, self.board, self._after_animation)

    def _move_board(self, board, direction):
        size = self.size
        gained = 0
        new = [[0] * size for _ in range(size)]

        def compress_and_merge(line):
            nonlocal gained
            line = [x for x in line if x != 0]
            merged = []
            i = 0
            while i < len(line):
                if i + 1 < len(line) and line[i] == line[i + 1]:
                    merged.append(line[i] * 2)
                    gained += line[i] * 2
                    i += 2
                else:
                    merged.append(line[i])
                    i += 1
            merged += [0] * (size - len(merged))
            return merged

        if direction == "left":
            for r in range(size):
                new[r] = compress_and_merge(board[r])
        elif direction == "right":
            for r in range(size):
                rev = board[r][::-1]
                merged = compress_and_merge(rev)
                new[r] = merged[::-1]
        elif direction == "up":
            for c in range(size):
                col = [board[r][c] for r in range(size)]
                merged = compress_and_merge(col)
                for r in range(size):
                    new[r][c] = merged[r]
        elif direction == "down":
            for c in range(size):
                col = [board[r][c] for r in range(size)][::-1]
                merged = compress_and_merge(col)
                merged = merged[::-1]
                for r in range(size):
                    new[r][c] = merged[r]
        return new, gained

    def _animate_transition(self, old_board, new_board, callback):
        """Simple frame-based animation."""
        frames = 8
        interval = 20

        def step(frame):
            if self.game_over_flag:
                callback()
                return
            ratio = frame / frames
            for r in range(self.size):
                for c in range(self.size):
                    val_old = old_board[r][c]
                    val_new = new_board[r][c]
                    # Show new value only in last frames for smoothness
                    if frame < frames - 2:
                        val = val_old
                    else:
                        val = val_new
                    rect, text = self.tiles[(r, c)]
                    if val == 0:
                        self.canvas.itemconfig(rect, fill=self.theme["empty_cell"])
                        self.canvas.itemconfig(text, text="")
                    else:
                        bg, fg = TILE_STYLES.get(val, DEFAULT_TILE_STYLE)
                        self.canvas.itemconfig(rect, fill=bg)
                        self.canvas.itemconfig(text, text=str(val), fill=fg)
            if frame < frames:
                self.root.after(interval, lambda: step(frame + 1))
            else:
                callback()

        step(0)

    def _after_animation(self):
        self.animating = False
        self.update_ui()

        # Check win condition
        if not self.win_achieved and self._check_win():
            self.win_achieved = True
            messagebox.showinfo("تبریک!", f"شما به عدد {self.win_target} رسیدید! می‌توانید به بازی ادامه دهید.")

        # Check lose
        if not board_has_moves(self.board):
            self.game_over("حرکتی ممکن نیست!")

    def _check_win(self):
        for row in self.board:
            if any(val >= self.win_target for val in row):
                return True
        return False

    def game_over(self, reason):
        self.game_over_flag = True
        if self.timer_after_id:
            self.root.after_cancel(self.timer_after_id)
        messagebox.showinfo("پایان بازی", f"{reason}\nامتیاز نهایی: {self.score}")

    def undo_move(self):
        if self.animating or self.game_over_flag:
            return
        if not self.undo_stack:
            messagebox.showinfo("برگشت", "حرکتی برای برگشت وجود ندارد.")
            return
        prev_board, prev_score = self.undo_stack.pop()
        self.board = prev_board
        self.score = prev_score
        self.update_ui()

    def save_and_exit(self):
        """Save current state to DB and return to main menu."""
        self._save_game()
        self.exit_to_menu()

    def _save_game(self):
        self.db.save_game(
            board=self.board,
            score=self.score,
            size=self.size,
            mode=self.mode,
            time_left=self.time_left if self.mode == "challenge" else 0,
            best_score=self.best_score,
            win_target=self.win_target,
            theme=self.theme_name
        )

    def exit_to_menu(self):
        if self.timer_after_id:
            self.root.after_cancel(self.timer_after_id)
        self.root.destroy()
        menu_root = tk.Tk()
        MainMenu(menu_root)
        menu_root.mainloop()


# ---------------------------- Application Entry Point ----------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = MainMenu(root)
    root.mainloop()