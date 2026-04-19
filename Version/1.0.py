import tkinter as tk
import random


# --------------------------
# تنظیمات رنگ‌ها و ظاهر
# --------------------------
BACKGROUND_COLOR = "#bbada0"
EMPTY_CELL_COLOR = "#cdc1b4"

TILE_COLORS = {
    2:    ("#eee4da", "#776e65"),
    4:    ("#ede0c8", "#776e65"),
    8:    ("#f2b179", "white"),
    16:   ("#f59563", "white"),
    32:   ("#f67c5f", "white"),
    64:   ("#f65e3b", "white"),
    128:  ("#edcf72", "#776e65"),
    256:  ("#edcc61", "#776e65"),
    512:  ("#edc850", "#776e65"),
    1024: ("#edc53f", "white"),
    2048: ("#edc22e", "white"),
}

DEFAULT_TILE_COLOR = ("#3c3a32", "white")


# --------------------------
# کلاس اصلی بازی
# --------------------------
class Game2048:
    def __init__(self, root, size=4):
        self.root = root
        self.size = max(3, min(size, 8))  # محدود: ۳ تا ۸
        self.board = [[0] * self.size for _ in range(self.size)]
        self.score = 0

        self.root.title("2048 - Python Tk")
        self.root.resizable(False, False)

        self.main_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR, bd=10)
        self.main_frame.grid()

        self.cells = []
        self._build_grid()

        self.spawn_tile()
        self.spawn_tile()
        self.update_ui()

        self.root.bind("<Up>", lambda e: self.handle_move("up"))
        self.root.bind("<Down>", lambda e: self.handle_move("down"))
        self.root.bind("<Left>", lambda e: self.handle_move("left"))
        self.root.bind("<Right>", lambda e: self.handle_move("right"))

    # --------------------------
    # ساخت گرافیکی جدول
    # --------------------------
    def _build_grid(self):
        for r in range(self.size):
            row_cells = []
            for c in range(self.size):
                cell = tk.Frame(
                    self.main_frame,
                    bg=EMPTY_CELL_COLOR,
                    width=100,
                    height=100
                )
                cell.grid(row=r, column=c, padx=5, pady=5)

                label = tk.Label(
                    self.main_frame,
                    text="",
                    bg=EMPTY_CELL_COLOR,
                    font=("Helvetica", 32, "bold"),
                    width=4,
                    height=2
                )
                label.grid(row=r, column=c)
                row_cells.append(label)
            self.cells.append(row_cells)

    # --------------------------
    # اضافه کردن عدد جدید
    # --------------------------
    def spawn_tile(self):
        empty = [(r, c) for r in range(self.size)
                 for c in range(self.size) if self.board[r][c] == 0]
        if not empty:
            return
        r, c = random.choice(empty)
        self.board[r][c] = random.choice([2, 2, 2, 4])

    # --------------------------
    # به‌روزرسانی ظاهر
    # --------------------------
    def update_ui(self):
        for r in range(self.size):
            for c in range(self.size):
                value = self.board[r][c]
                label = self.cells[r][c]

                if value == 0:
                    label.config(text="", bg=EMPTY_CELL_COLOR)
                else:
                    color_bg, color_text = TILE_COLORS.get(value, DEFAULT_TILE_COLOR)
                    label.config(text=str(value), bg=color_bg, fg=color_text)

        self.root.update_idletasks()

    # --------------------------
    # حرکت دادن
    # --------------------------
    def handle_move(self, direction):
        moved = False

        if direction == "left":
            for r in range(self.size):
                new_row, changed = self.compress_and_merge(self.board[r])
                self.board[r] = new_row
                moved = moved or changed

        elif direction == "right":
            for r in range(self.size):
                reversed_row = self.board[r][::-1]
                new_row, changed = self.compress_and_merge(reversed_row)
                self.board[r] = new_row[::-1]
                moved = moved or changed

        elif direction == "up":
            for c in range(self.size):
                col = [self.board[r][c] for r in range(self.size)]
                new_col, changed = self.compress_and_merge(col)
                for r in range(self.size):
                    self.board[r][c] = new_col[r]
                moved = moved or changed

        elif direction == "down":
            for c in range(self.size):
                col = [self.board[r][c] for r in range(self.size)][::-1]
                new_col, changed = self.compress_and_merge(col)
                new_col = new_col[::-1]
                for r in range(self.size):
                    self.board[r][c] = new_col[r]
                moved = moved or changed

        if moved:
            self.spawn_tile()
            self.update_ui()

        if self.check_game_over():
            self.show_game_over()

    # --------------------------
    # فشرده‌سازی و ادغام
    # --------------------------
    def compress_and_merge(self, lst):
        new = [i for i in lst if i != 0]
        changed = len(new) != len(lst)

        # merge
        i = 0
        while i < len(new)-1:
            if new[i] == new[i+1]:
                new[i] *= 2
                self.score += new[i]
                new.pop(i+1)
                changed = True
            i += 1

        new += [0] * (self.size - len(new))
        return new, changed

    # --------------------------
    # پایان بازی
    # --------------------------
    def check_game_over(self):
        if any(0 in row for row in self.board):
            return False

        for r in range(self.size):
            for c in range(self.size - 1):
                if self.board[r][c] == self.board[r][c + 1]:
                    return False

        for c in range(self.size):
            for r in range(self.size - 1):
                if self.board[r][c] == self.board[r + 1][c]:
                    return False

        return True

    def show_game_over(self):
        top = tk.Toplevel(self.root)
        top.title("Game Over")
        tk.Label(top, text=f"Game Over!\nScore: {self.score}",
                 font=("Helvetica", 22)).pack(padx=20, pady=20)
        tk.Button(top, text="Exit", command=self.root.destroy).pack(pady=10)


# --------------------------
# اجرای برنامه
# --------------------------
if __name__ == "__main__":
    root = tk.Tk()
    game = Game2048(root, size=4)  # اندازه دلخواه: 3 تا 8
    root.mainloop()