import tkinter as tk
import random
import time
import threading

# ================================
#       رنگ‌ها و ظاهر مدرن
# ================================
BACKGROUND = "#2b2d42"
EMPTY_CELL = "#3a3d55"

TILE_STYLES = {
    2: ("#8ecae6", "black"),
    4: ("#219ebc", "white"),
    8: ("#ffb703", "black"),
    16: ("#fb8500", "white"),
    32: ("#ff006e", "white"),
    64: ("#d90429", "white"),
    128: ("#a29bfe", "black"),
    256: ("#6c5ce7", "white"),
    512: ("#00b4d8", "white"),
    1024: ("#0077b6", "white"),
    2048: ("#03045e", "white"),
}

DEFAULT_TILE_STYLE = ("#4cc9f0", "white")


# ================================
#        کلاس اصلی بازی
# ================================
class Game2048:
    def __init__(self, root, size):
        self.root = root
        self.size = size
        self.score = 0
        self.animating = False

        self.board = [[0] * size for _ in range(size)]

        self.root.title("2048 Modern Edition")
        self.root.configure(bg=BACKGROUND)

        self.frame = tk.Frame(self.root, bg=BACKGROUND)
        self.frame.pack(padx=20, pady=20)

        self.cells = []
        self.build_grid()

        self.spawn()
        self.spawn()
        self.update_board()

        self.root.bind("<Key>", self.handle)

    # -------------------------------
    #   ساخت جدول
    # -------------------------------
    def build_grid(self):
        for r in range(self.size):
            row = []
            for c in range(self.size):
                frame = tk.Frame(
                    self.frame,
                    width=100,
                    height=100,
                    bg=EMPTY_CELL
                )
                frame.grid(row=r, column=c, padx=5, pady=5)

                label = tk.Label(
                    frame,
                    text="",
                    bg=EMPTY_CELL,
                    fg="white",
                    font=("Calibri", 30, "bold")
                )
                label.place(relx=0.5, rely=0.5, anchor="center")

                row.append(label)
            self.cells.append(row)

    # -------------------------------
    #   اضافه کردن عدد جدید
    # -------------------------------
    def spawn(self):
        empty = [(r, c) for r in range(self.size)
                 for c in range(self.size) if self.board[r][c] == 0]
        if empty:
            r, c = random.choice(empty)
            self.board[r][c] = random.choice([2, 2, 4])

    # -------------------------------
    #   به‌روزرسانی گرافیکی صفحه
    # -------------------------------
    def update_board(self):
        for r in range(self.size):
            for c in range(self.size):
                val = self.board[r][c]
                label = self.cells[r][c]

                if val == 0:
                    label.config(text="", bg=EMPTY_CELL)
                else:
                    bg, fg = TILE_STYLES.get(val, DEFAULT_TILE_STYLE)
                    label.config(text=str(val), bg=bg, fg=fg)

        self.root.update_idletasks()

    # -------------------------------
    #   انیمیشن حرکت (Slide)
    # -------------------------------
    def animate_slide(self, old_board, new_board):
        self.animating = True

        frames = 6
        for frame in range(1, frames + 1):
            for r in range(self.size):
                for c in range(self.size):
                    start = old_board[r][c]
                    end = new_board[r][c]
                    if start != end:
                        ratio = frame / frames
                        val = int(start + (end - start) * ratio)
                        label = self.cells[r][c]
                        bg, fg = TILE_STYLES.get(val, DEFAULT_TILE_STYLE)
                        label.config(text=str(val) if val else "", bg=bg)
            self.root.update()
            time.sleep(0.02)

        self.animating = False

    # -------------------------------
    #   انیمیشن ادغام (Pulse)
    # -------------------------------
    def animate_merge(self, r, c):
        label = self.cells[r][c]
        for size in (32, 36, 40, 36, 32):
            label.config(font=("Calibri", size, "bold"))
            self.root.update()
            time.sleep(0.02)

    # -------------------------------
    #   فشرده‌سازی + ادغام با انیمیشن
    # -------------------------------
    def merge_line(self, line, r=None, vertical=False):
        new = [i for i in line if i != 0]
        merged = []
        skip = False

        i = 0
        while i < len(new):
            if i+1 < len(new) and new[i] == new[i+1]:
                merged_val = new[i] * 2
                merged.append(merged_val)

                if r is not None:
                    c = merged.index(merged_val)
                    pos = (c, r) if vertical else (r, c)
                    threading.Thread(target=self.animate_merge, args=pos).start()

                i += 2
            else:
                merged.append(new[i])
                i += 1

        merged += [0] * (self.size - len(merged))
        return merged

    # -------------------------------
    #   مدیریت حرکت
    # -------------------------------
    def handle(self, event):
        if self.animating:
            return

        key = event.keysym
        old_board = [row[:] for row in self.board]

        moved = False

        if key == "Left":
            for r in range(self.size):
                new = self.merge_line(self.board[r], r)
                if new != self.board[r]:
                    moved = True
                self.board[r] = new

        elif key == "Right":
            for r in range(self.size):
                reversed_row = self.board[r][::-1]
                new = self.merge_line(reversed_row, r)[::-1]
                if new != self.board[r]:
                    moved = True
                self.board[r] = new

        elif key == "Up":
            for c in range(self.size):
                col = [self.board[r][c] for r in range(self.size)]
                new = self.merge_line(col, c, vertical=True)
                for r in range(self.size):
                    if self.board[r][c] != new[r]:
                        moved = True
                    self.board[r][c] = new[r]

        elif key == "Down":
            for c in range(self.size):
                col = [self.board[r][c] for r in range(self.size)][::-1]
                new = self.merge_line(col, c, vertical=True)[::-1]
                for r in range(self.size):
                    if self.board[r][c] != new[r]:
                        moved = True
                    self.board[r][c] = new[r]

        if moved:
            self.spawn()
            threading.Thread(target=self.animate_slide, args=(old_board, self.board)).start()

        self.update_board()


# ================================
#       منوی انتخاب اندازه
# ================================
class StartMenu:
    def __init__(self, root):
        self.root = root
        root.title("2048 Modern Menu")
        root.configure(bg="#1d1f2f")

        tk.Label(root, text="2048 Modern Edition",
                 font=("Calibri", 30, "bold"),
                 fg="white", bg="#1d1f2f").pack(pady=25)

        tk.Label(root, text="Select board size:",
                 font=("Calibri", 16),
                 fg="#dddddd", bg="#1d1f2f").pack()

        self.size_var = tk.IntVar(value=4)

        tk.Scale(root, from_=3, to=8, orient="horizontal",
                 variable=self.size_var, length=250,
                 bg="#1d1f2f", fg="white", troughcolor="#3a3d55").pack(pady=10)

        tk.Button(root, text="Start Game",
                  font=("Calibri", 18),
                  bg="#4cc9f0", fg="black",
                  width=12,
                  command=self.start_game).pack(pady=25)

    def start_game(self):
        size = self.size_var.get()
        for widget in self.root.winfo_children():
            widget.destroy()
        Game2048(self.root, size)


# ================================
#       اجرا
# ================================
if __name__ == "__main__":
    root = tk.Tk()
    StartMenu(root)
    root.mainloop()