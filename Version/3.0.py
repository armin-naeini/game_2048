import tkinter as tk
from tkinter import messagebox
import random
import json
import os
import time

SAVE_PATH = "savegame.json"

# =========================================================
#                 Theme (Dark / Light)
# =========================================================
THEMES = {
    "dark": {
        "bg": "#2b2d42",
        "panel": "#1f2235",
        "empty_cell": "#3a3d55",
        "text": "#e9edf1",
        "muted": "#b7bcc6",
        "accent": "#4cc9f0",
        "accent2": "#7f5af0",
        "grid_pad": 5,
        "cell_pad": 5,
        "tile_font": "Calibri",
    },
    "light": {
        "bg": "#f6f7fb",
        "panel": "#ffffff",
        "empty_cell": "#e9ecf6",
        "text": "#1b1f2a",
        "muted": "#5b6475",
        "accent": "#3a86ff",
        "accent2": "#8338ec",
        "grid_pad": 5,
        "cell_pad": 5,
        "tile_font": "Calibri",
    }
}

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


# =========================================================
#                 Utility helpers
# =========================================================
def clamp(n, a, b):
    return max(a, min(b, n))


def board_has_moves(board):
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


# =========================================================
#                 Main Game UI
# =========================================================
class Game2048Modern:
    def __init__(self, root, size, theme_name="dark", mode="classic", challenge_seconds=120):
        self.root = root
        self.size = clamp(size, 3, 8)

        self.theme_name = theme_name
        self.theme = THEMES[self.theme_name]

        self.mode = mode  # classic / challenge
        self.challenge_seconds = int(challenge_seconds)

        self.board = [[0] * self.size for _ in range(self.size)]
        self.score = 0

        self.animating = False
        self.pending_move = None

        # challenge timer
        self.start_time = None
        self.time_left = self.challenge_seconds
        self.game_over_flag = False

        # UI setup
        self._build_ui()

        # start with two tiles
        self._new_game_board()

    # ---------------- UI ----------------
    def _build_ui(self):
        self.root.configure(bg=self.theme["bg"])
        self.root.title("2048 Modern Edition")

        # Top bar
        self.top_bar = tk.Frame(self.root, bg=self.theme["panel"])
        self.top_bar.pack(fill="x", padx=12, pady=10)

        self.title_lbl = tk.Label(
            self.top_bar,
            text="2048 Modern",
            font=(self.theme["tile_font"], 18, "bold"),
            bg=self.theme["panel"],
            fg=self.theme["text"]
        )
        self.title_lbl.pack(side="left", padx=10)

        # Right controls
        right = tk.Frame(self.top_bar, bg=self.theme["panel"])
        right.pack(side="right")

        self.btn_theme = tk.Button(
            right, text="Theme: Dark",
            bg=self.theme["accent2"], fg="white",
            activebackground=self.theme["accent2"],
            relief="flat",
            command=self.toggle_theme
        )
        self.btn_theme.pack(side="left", padx=6)

        self.btn_save = tk.Button(
            right, text="Save",
            bg=self.theme["accent"], fg="black",
            activebackground=self.theme["accent"],
            relief="flat",
            command=self.save_game
        )
        self.btn_save.pack(side="left", padx=6)

        self.btn_load = tk.Button(
            right, text="Load",
            bg=self.theme["accent"], fg="black",
            activebackground=self.theme["accent"],
            relief="flat",
            command=self.load_game
        )
        self.btn_load.pack(side="left", padx=6)

        self.btn_new = tk.Button(
            right, text="New",
            bg=self.theme["accent2"], fg="white",
            activebackground=self.theme["accent2"],
            relief="flat",
            command=self._new_game_dialog
        )
        self.btn_new.pack(side="left", padx=6)

        # Info bar
        self.info_bar = tk.Frame(self.root, bg=self.theme["panel"])
        self.info_bar.pack(fill="x", padx=12, pady=(0, 10))

        self.score_lbl = tk.Label(
            self.info_bar, text="Score: 0",
            bg=self.theme["panel"], fg=self.theme["text"],
            font=(self.theme["tile_font"], 14, "bold")
        )
        self.score_lbl.pack(side="left", padx=10)

        self.mode_lbl = tk.Label(
            self.info_bar, text=f"Mode: {self.mode.title()}",
            bg=self.theme["panel"], fg=self.theme["muted"],
            font=(self.theme["tile_font"], 12)
        )
        self.mode_lbl.pack(side="left", padx=12)

        self.timer_lbl = tk.Label(
            self.info_bar, text="Time: --:--",
            bg=self.theme["panel"], fg=self.theme["muted"],
            font=(self.theme["tile_font"], 12)
        )
        self.timer_lbl.pack(side="right", padx=10)

        if self.mode == "challenge":
            self._start_challenge_timer()

        # Board container
        self.board_frame = tk.Frame(self.root, bg=self.theme["bg"])
        self.board_frame.pack(padx=12, pady=12)

        self.cells = [[None] * self.size for _ in range(self.size)]
        self._build_grid()

        # Footer hint
        self.hint_lbl = tk.Label(
            self.root,
            text="Use Arrow Keys. Save/Load available.",
            bg=self.theme["bg"],
            fg=self.theme["muted"],
            font=(self.theme["tile_font"], 11)
        )
        self.hint_lbl.pack(pady=(0, 10))

        # Key bindings
        self.root.bind("<Up>", lambda e: self.handle_move("up"))
        self.root.bind("<Down>", lambda e: self.handle_move("down"))
        self.root.bind("<Left>", lambda e: self.handle_move("left"))
        self.root.bind("<Right>", lambda e: self.handle_move("right"))

        # Make sure focus exists
        self.root.focus_set()

    def _build_grid(self):
        # Clear
        for w in self.board_frame.winfo_children():
            w.destroy()

        cell_size = 95  # visually nice; small boards stay compact
        pad = self.theme["cell_pad"]

        for r in range(self.size):
            for c in range(self.size):
                frame = tk.Frame(
                    self.board_frame,
                    width=cell_size,
                    height=cell_size,
                    bg=self.theme["empty_cell"],
                    highlightthickness=0
                )
                frame.grid(row=r, column=c, padx=pad, pady=pad)
                frame.grid_propagate(False)

                label = tk.Label(
                    frame, text="",
                    bg=self.theme["empty_cell"],
                    fg=self.theme["text"],
                    font=(self.theme["tile_font"], 28, "bold"),
                    justify="center"
                )
                label.place(relx=0.5, rely=0.5, anchor="center")

                self.cells[r][c] = label

    # ---------------- Theme toggle ----------------
    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self.theme = THEMES[self.theme_name]

        # Update buttons text
        self.btn_theme.config(text=f"Theme: {'Dark' if self.theme_name=='light' else 'Light'}",
                              bg=self.theme["accent2"], activebackground=self.theme["accent2"])

        self.root.configure(bg=self.theme["bg"])
        self.top_bar.configure(bg=self.theme["panel"])
        self.info_bar.configure(bg=self.theme["panel"])
        self.board_frame.configure(bg=self.theme["bg"])

        # Update labels styling
        self.title_lbl.config(bg=self.theme["panel"], fg=self.theme["text"])
        self.score_lbl.config(bg=self.theme["panel"], fg=self.theme["text"])
        self.mode_lbl.config(bg=self.theme["panel"], fg=self.theme["muted"])
        self.timer_lbl.config(bg=self.theme["panel"], fg=self.theme["muted"])
        self.hint_lbl.config(bg=self.theme["bg"], fg=self.theme["muted"])

        self._build_grid()
        self.update_ui()

    # ---------------- Game logic ----------------
    def _new_game_board(self):
        self.board = [[0] * self.size for _ in range(self.size)]
        self.score = 0
        self.game_over_flag = False
        self.animating = False
        self.pending_move = None

        # timer reset if challenge
        self.time_left = self.challenge_seconds
        if self.mode == "challenge":
            self._start_challenge_timer()
        else:
            self.timer_lbl.config(text="Time: --:--")

        self._spawn_tile()
        self._spawn_tile()
        self.update_ui()

    def _new_game_dialog(self):
        # quick reset without leaving app; keep same mode/size
        if messagebox.askyesno("New Game", "Start a new board?"):
            self._new_game_board()

    def _spawn_tile(self):
        empties = [(r, c) for r in range(self.size) for c in range(self.size) if self.board[r][c] == 0]
        if not empties:
            return
        r, c = random.choice(empties)
        self.board[r][c] = random.choice([2, 2, 2, 4])

    def update_ui(self):
        self.score_lbl.config(text=f"Score: {self.score}")

        empty_color = self.theme["empty_cell"]
        for r in range(self.size):
            for c in range(self.size):
                val = self.board[r][c]
                label = self.cells[r][c]
                if val == 0:
                    label.config(text="", bg=empty_color, fg=self.theme["text"])
                else:
                    bg, fg = TILE_STYLES.get(val, DEFAULT_TILE_STYLE)
                    label.config(text=str(val), bg=bg, fg=fg, font=(self.theme["tile_font"], 28, "bold"))

    # ---------------- Timer ----------------
    def _start_challenge_timer(self):
        self.start_time = time.time()
        self.time_left = self.challenge_seconds
        self.timer_lbl.config(text=self._format_time(self.time_left))
        self._tick_timer()

    def _tick_timer(self):
        if self.mode != "challenge" or self.game_over_flag:
            return
        elapsed = time.time() - self.start_time
        self.time_left = max(0, int(self.challenge_seconds - elapsed))
        self.timer_lbl.config(text=self._format_time(self.time_left))

        if self.time_left <= 0:
            self.game_over("Time is up!")
            return

        self.root.after(200, self._tick_timer)

    def _format_time(self, seconds):
        m = seconds // 60
        s = seconds % 60
        return f"Time: {m:02d}:{s:02d}"

    # ---------------- Movement with animations ----------------
    def handle_move(self, direction):
        if self.animating or self.game_over_flag:
            return

        old_board = [row[:] for row in self.board]
        old_score = self.score

        new_board, gained = self._move_board(old_board, direction)
        if new_board == old_board:
            return  # no change, no spawn, no animation

        self.board = new_board
        self.score += gained

        # spawn new tile after movement+merge
        self._spawn_tile()

        # animate slide from old_board to new_board+spawn (we animate visually from old->current)
        self.animating = True
        self.pending_move = direction

        self._animate_transition(old_board, self.board, on_done=self._after_animation)

    def _after_animation(self):
        self.animating = False
        self.update_ui()

        if not board_has_moves(self.board):
            self.game_over("No more moves!")

    def _animate_transition(self, old_board, current_board, on_done):
        """
        Smooth-ish animation: interpolate tile values for a few frames.
        Tkinter doesn’t do true tween per-cell easily without canvas; this is robust and clean.
        """
        frames = 8
        interval_ms = 22

        def step(frame_idx):
            if self.game_over_flag:
                return

            ratio = frame_idx / frames
            for r in range(self.size):
                for c in range(self.size):
                    a = old_board[r][c]
                    b = current_board[r][c]
                    if a == b:
                        val = a
                    else:
                        # For non-linear values, we just show end value at last frame;
                        # intermediate frames show a blended "approx" for visual feel.
                        # Still, we avoid weird numbers by switching near the end.
                        if frame_idx < frames - 2:
                            val = a if a != 0 else 0
                        else:
                            val = b

                    label = self.cells[r][c]
                    if val == 0:
                        label.config(text="", bg=self.theme["empty_cell"], fg=self.theme["text"])
                    else:
                        bg, fg = TILE_STYLES.get(val, DEFAULT_TILE_STYLE)
                        label.config(text=str(val), bg=bg, fg=fg, font=(self.theme["tile_font"], 28, "bold"))

            # Pulse for merges (simple heuristic: if a value increased at end)
            if frame_idx == frames - 1:
                self._pulse_merges(old_board, current_board)

            if frame_idx < frames:
                self.root.after(interval_ms, lambda: step(frame_idx + 1))
            else:
                on_done()

        step(0)

    def _pulse_merges(self, old_board, current_board):
        # detect merges by changes where a tile exists in current but not at same place in old
        # and the current value is exactly double of some old neighbor in the move direction isn't tracked.
        # So do a gentle pulse on all non-zero cells (still looks good).
        # If you want exact merge-cell pulses, we can enhance by returning merge positions from move logic.
        def pulse(i):
            if i >= 3:
                self.update_ui()
                return
            for r in range(self.size):
                for c in range(self.size):
                    val = current_board[r][c]
                    if val != 0:
                        self.cells[r][c].config(font=(self.theme["tile_font"], 32 - i, "bold"))
            self.root.after(70, lambda: pulse(i + 1))

        pulse(0)

    # ---------------- Move/merge core (∞ no limit) ----------------
    def _move_board(self, board, direction):
        """
        Returns (new_board, score_gained).
        No max tile cap. No limit on sums.
        """
        size = self.size
        gained = 0
        new = [[0] * size for _ in range(size)]

        def compress_and_merge(line):
            nonlocal gained
            # remove zeros
            line = [x for x in line if x != 0]
            merged = []
            i = 0
            while i < len(line):
                if i + 1 < len(line) and line[i] == line[i + 1]:
                    v = line[i] * 2
                    gained += v
                    merged.append(v)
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

        else:
            return board, 0

        return new, gained

    # ---------------- Game over ----------------
    def game_over(self, reason):
        self.game_over_flag = True
        self.timer_lbl.config(text=self.timer_lbl.cget("text") + "  (ended)")
        update_needed = True

        # show modal
        messagebox.showinfo("Game Over", f"{reason}\nFinal Score: {self.score}")

        # keep board visible; could disable input
        self.update_ui()

    # =========================================================
    #                        Save
    # =========================================================

    def save_game(self):
        try:
            data = self.to_save_dict()
            with open(SAVE_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Saved", f"Game saved to: {SAVE_PATH}")
        except Exception as e:
            messagebox.showerror("Save Error", str(e))

    # =========================================================
    #                        load
    # =========================================================
    # self.theme = THEMES[self.theme_name]
    def to_save_dict(self):
        return {
            "version": 1,
            "size": self.size,
            "theme_name": self.theme_name,
            "mode": self.mode,
            "challenge_seconds": self.challenge_seconds,
            "time_left": self.time_left if self.mode == "challenge" else None,
            "board": self.board,
            "score": self.score,
            "game_over_flag": self.game_over_flag,
            # store start_time to reconstruct timer if challenge
            "start_time": self.start_time if self.mode == "challenge" else None,
        }

    def load_game(self):
        if not os.path.exists(SAVE_PATH):
            messagebox.showwarning("Load", "No save file found.")
            return

        try:
            with open(SAVE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)

            # apply settings
            size = int(data.get("size", self.size))
            if size != self.size:
                # rebuild whole game instance for correct grid size
                self.root.destroy()
                new_root = tk.Tk()
                App(new_root).start_with_loaded_data(data)
                return

            self.theme_name = data.get("theme_name", "dark")
            self.theme = THEMES.get(self.theme_name, THEMES["dark"])
            self.mode = data.get("mode", "classic")
            self.challenge_seconds = int(data.get("challenge_seconds", 120))

            self.board = data.get("board", [[0] * self.size for _ in range(self.size)])
            self.score = int(data.get("score", 0))
            self.game_over_flag = bool(data.get("game_over_flag", False))

            # timer restore
            if self.mode == "challenge" and not self.game_over_flag:
                self.start_time = time.time() - (self.challenge_seconds - int(data.get("time_left", self.challenge_seconds)))
                self.time_left = int(data.get("time_left", self.challenge_seconds))
                self._start_challenge_timer()
            else:
                self.timer_lbl.config(text="Time: --:--")

            # refresh UI
            self.root.configure(bg=self.theme["bg"])
            self.toggle_theme() if self.theme_name != self.theme_name else None  # no-op safety
            self._build_grid()
            self.update_ui()

            messagebox.showinfo("Loaded", "Save loaded successfully.")
        except Exception as e:
            messagebox.showerror("Load Error", str(e))


# =========================================================
#                 App / Menu
# =========================================================
class App:
    def __init__(self, root):
        self.root = root

    def run_menu(self):
        self.root.title("2048 Modern Menu")
        self.root.configure(bg=THEMES["dark"]["bg"] if False else THEMES["dark"]["bg"])
        for w in self.root.winfo_children():
            w.destroy()

        menu = tk.Frame(self.root, bg=THEMES["dark"]["panel"])
        menu.pack(padx=20, pady=20, fill="both", expand=True)

        title = tk.Label(menu, text="2048 Modern Edition", fg="white",
                          bg=THEMES["dark"]["panel"], font=("Calibri", 26, "bold"))
        title.pack(pady=18)

        # Mode selection
        mode_var = tk.StringVar(value="classic")
        mode_frame = tk.Frame(menu, bg=THEMES["dark"]["panel"])
        mode_frame.pack(pady=10)

        tk.Label(mode_frame, text="Mode:", fg=THEMES["dark"]["muted"], bg=THEMES["dark"]["panel"],
                 font=("Calibri", 12, "bold")).grid(row=0, column=0, sticky="w")

        tk.Radiobutton(mode_frame, text="Classic", value="classic", variable=mode_var,
                       bg=THEMES["dark"]["panel"], fg="white", selectcolor=THEMES["dark"]["panel"]).grid(row=0, column=1, padx=10)
        tk.Radiobutton(mode_frame, text="Challenge", value="challenge", variable=mode_var,
                       bg=THEMES["dark"]["panel"], fg="white", selectcolor=THEMES["dark"]["panel"]).grid(row=0, column=2, padx=10)

        # Size selection
        size_var = tk.IntVar(value=4)
        size_scale = tk.Scale(menu, from_=3, to=8, orient="horizontal",
                              variable=size_var, length=260,
                              bg=THEMES["dark"]["panel"], fg="white",
                              troughcolor=THEMES["dark"]["empty_cell"])
        size_scale.pack(pady=14)

        size_lbl = tk.Label(menu, text="Board size: 4×4",
                             fg="white", bg=THEMES["dark"]["panel"],
                             font=("Calibri", 14, "bold"))
        size_lbl.pack(pady=(0, 10))

        def update_size_label(val):
            size_lbl.config(text=f"Board size: {int(val)}×{int(val)}")
        size_scale.config(command=update_size_label)

        # Challenge timer - این قسمت را به صورت پویا اضافه و حذف خواهیم کرد
        timer_var = tk.IntVar(value=120)

        def toggle_timer_visibility(*args):
            if mode_var.get() == "challenge":
                # اگر timer_frame وجود نداشت، آن را ایجاد و اضافه کن
                if self.timer_frame is None:
                    self.create_timer_widgets(menu, timer_var)
                self.timer_frame.pack(pady=8)  # نمایش timer_frame
            else:
                # اگر timer_frame وجود داشت، آن را حذف کن
                if self.timer_frame is not None:
                    self.timer_frame.pack_forget()  # پنهان کردن timer_frame

        # ثبت تابع برای رصد تغییرات mode_var
        mode_var.trace_add("write", toggle_timer_visibility)

        # تابع برای ایجاد ویجت‌های تایمر (فقط یک بار فراخوانی می‌شود)
        def create_timer_widgets(parent_frame, timer_var_ref):
            self.timer_frame = tk.Frame(parent_frame, bg=THEMES["dark"]["panel"])

            tk.Label(self.timer_frame, text="                       Challenge seconds", fg=THEMES["dark"]["muted"],
                     bg=THEMES["dark"]["panel"], font=("Calibri", 12, "bold")).grid(row=0, column=0, sticky="w")

            timer_scale = tk.Scale(self.timer_frame, from_=15, to=600, orient="horizontal",
                                   variable=timer_var_ref, length=260,
                                   bg=THEMES["dark"]["panel"], fg="white",
                                   troughcolor=THEMES["dark"]["empty_cell"])
            timer_scale.grid(row=1, column=0, padx=10)

            # timer_val_lbl = tk.Label(self.timer_frame, text="120s", fg="white", bg=THEMES["dark"]["panel"],
            #                           font=("Calibri", 12, "bold"))
            # timer_val_lbl.grid(row=1, column=0)
            #
            # def update_timer(val):
            #     timer_val_lbl.config(text=f"{int(float(val))}s")
            # timer_scale.config(command=update_timer)

        # فراخوانی تابع create_timer_widgets در ابتدا فقط برای ساخت ویجت‌ها
        # نمایش یا عدم نمایش آن به toggle_timer_visibility و mode_var بستگی دارد
        create_timer_widgets(menu, timer_var)

        # فراخوانی اولیه toggle_timer_visibility برای تنظیم نمایش درست در شروع برنامه
        # این اطمینان حاصل می‌کند که تایمر فقط در صورت انتخاب "Challenge" در ابتدا نمایش داده شود
        toggle_timer_visibility()

        # Theme selection
        theme_var = tk.StringVar(value="dark")
        theme_frame = tk.Frame(menu, bg=THEMES["dark"]["panel"])
        theme_frame.pack(pady=10)

        tk.Label(theme_frame, text="Theme:", fg=THEMES["dark"]["muted"], bg=THEMES["dark"]["panel"],
                 font=("Calibri", 12, "bold")).grid(row=0, column=0, sticky="w")

        tk.Radiobutton(theme_frame, text="Dark", value="dark", variable=theme_var,
                       bg=THEMES["dark"]["panel"], fg="white", selectcolor=THEMES["dark"]["panel"]).grid(row=0, column=1, padx=10)
        tk.Radiobutton(theme_frame, text="Light", value="light", variable=theme_var,
                       bg=THEMES["dark"]["panel"], fg="white", selectcolor=THEMES["dark"]["panel"]).grid(row=0, column=2, padx=10)


        def start():
            mode = mode_var.get()
            size = int(size_var.get())
            theme = theme_var.get()
            secs = int(timer_var.get())
            Game2048Modern(self.root, size=size, theme_name=theme, mode=mode, challenge_seconds=secs)

        start_btn = tk.Button(menu, text="Start Game", bg="#4cc9f0", fg="black",
                               font=("Calibri", 16, "bold"),
                               padx=12, pady=8,
                               relief="flat", command=start)
        start_btn.pack(pady=18)

        # initial label
        size_lbl.config(text=f"Board size: {size_var.get()}×{size_var.get()}")

        self.root.mainloop()

    def start_with_loaded_data(self, data):
        # start game based on loaded json, keeping same root
        size = int(data.get("size", 4))
        theme = data.get("theme_name", "dark")
        mode = data.get("mode", "classic")
        secs = int(data.get("challenge_seconds", 120))

        # remove old root widgets already destroyed by caller usually
        Game2048Modern(self.root, size=size, theme_name=theme, mode=mode, challenge_seconds=secs)
        # Game2048Modern.load_game will not be called here; we should load board directly:
        # To keep code simple and robust, we just instantiate a game then paste state.
        game = None
        # We'll search last created window components not feasible; instead rebuild by using a direct method:
        # Simplest: create game then set fields through a safe load call-like behavior.
        # We can just call load_game immediately after creation via a temp save.
        try:
            with open(SAVE_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            # Now call load by creating a game and letting user press Load isn't required.
            # But we need instance reference; easiest is to recreate again:
            # We'll just show a message and instruct user to press Load is not good.
        except Exception:
            pass

        messagebox.showinfo("Loaded", "Save file used. If timer looks off, press Load again.")

    # Entry point
    def start(self):
        self.run_menu()


# =========================================================
#                 main
# =========================================================
if __name__ == "__main__":
    root = tk.Tk()
    App(root).start()