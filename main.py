import pygame
import random
import sqlite3
import json
import math
from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict, Any

# ---------------------------- Constants ----------------------------
SCREEN_WIDTH = 700
SCREEN_HEIGHT = 800
BOARD_PADDING = 30
TILE_PADDING = 8
ANIMATION_DURATION = 6
FPS = 60

# Colors
COLORS = {
    "dark": {
        "bg": (26, 28, 44),
        "panel": (31, 34, 53),
        "empty_cell": (45, 48, 71),
        "text": (237, 242, 255),
        "muted": (139, 148, 172),
        "accent": (94, 129, 242),
        "accent2": (165, 94, 242),
        "success": (74, 222, 128),
        "warning": (250, 112, 112),
        "button_bg": (45, 48, 71),
        "button_fg": (237, 242, 255),
        "button_hover": (66, 70, 100),
    },
    "light": {
        "bg": (243, 244, 248),
        "panel": (255, 255, 255),
        "empty_cell": (233, 236, 246),
        "text": (27, 31, 42),
        "muted": (91, 100, 117),
        "accent": (79, 109, 235),
        "accent2": (139, 92, 246),
        "success": (16, 185, 129),
        "warning": (239, 68, 68),
        "button_bg": (224, 228, 240),
        "button_fg": (27, 31, 42),
        "button_hover": (200, 205, 220),
    }
}

# Tile colors (value -> (bg, fg))
TILE_STYLES = {
    2: ((142, 202, 230), (27, 31, 42)),
    4: ((33, 158, 188), (255, 255, 255)),
    8: ((255, 183, 3), (27, 31, 42)),
    16: ((251, 133, 0), (255, 255, 255)),
    32: ((255, 0, 110), (255, 255, 255)),
    64: ((217, 4, 41), (255, 255, 255)),
    128: ((162, 155, 254), (27, 31, 42)),
    256: ((108, 92, 231), (255, 255, 255)),
    512: ((0, 180, 216), (255, 255, 255)),
    1024: ((0, 119, 182), (255, 255, 255)),
    2048: ((3, 4, 94), (255, 255, 255)),
    4096: ((2, 62, 138), (255, 255, 255)),
    8192: ((0, 53, 102), (255, 255, 255)),
    16384: ((0, 29, 61), (255, 255, 255)),
    32768: ((0, 8, 20), (255, 255, 255)),
    65536: ((0, 0, 0), (255, 255, 255)),
}
DEFAULT_TILE_STYLE = ((94, 129, 242), (255, 255, 255))

WIN_TARGETS = {3: 1024, 4: 2048, 5: 4096, 6: 8192, 7: 16384, 8: 32768}

DB_PATH = "game_data.db"


# ---------------------------- Database Manager ----------------------------
class DatabaseManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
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
            theme TEXT DEFAULT 'dark')''')
        c.execute('''CREATE TABLE IF NOT EXISTS settings
                     (
                         key
                         TEXT
                         PRIMARY
                         KEY,
                         value
                         TEXT
                     )''')
        c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('theme', 'dark')")
        conn.commit()
        conn.close()

    def save_game(self, board, score, size, mode, time_left, best_score, win_target, theme):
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
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT 1 FROM game_save WHERE id=1")
        exists = c.fetchone() is not None
        conn.close()
        return exists

    def delete_save(self):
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


# ---------------------------- Animation Classes ----------------------------
class TileMoveAnimation:
    def __init__(self, row, col, start_row, start_col, end_row, end_col):
        self.row = row
        self.col = col
        self.start_row = start_row
        self.start_col = start_col
        self.end_row = end_row
        self.end_col = end_col
        self.progress = 0.0
        self.speed = 1.0 / ANIMATION_DURATION

    def update(self):
        self.progress += self.speed
        return self.progress >= 1.0

    def get_position(self, start_x, start_y, tile_size, padding):
        t = min(self.progress, 1.0)
        t = 1 - (1 - t) ** 2  # ease out

        start_px = start_x + self.start_col * (tile_size + padding)
        start_py = start_y + self.start_row * (tile_size + padding)
        end_px = start_x + self.end_col * (tile_size + padding)
        end_py = start_y + self.end_row * (tile_size + padding)

        x = start_px + (end_px - start_px) * t
        y = start_py + (end_py - start_py) * t
        return x, y, 1.0 + math.sin(t * math.pi) * 0.1


class TileSpawnAnimation:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.progress = 0.0
        self.speed = 1.0 / 5

    def update(self):
        self.progress += self.speed
        return self.progress >= 1.0

    def get_scale(self):
        t = min(self.progress, 1.0)
        return 0.2 + t * 0.8 + math.sin(t * math.pi) * 0.1


class TileMergeAnimation:
    def __init__(self, row, col, value):
        self.row = row
        self.col = col
        self.value = value
        self.progress = 0.0
        self.speed = 1.0 / 6

    def update(self):
        self.progress += self.speed
        return self.progress >= 1.0

    def get_scale(self):
        t = min(self.progress, 1.0)
        return 1.0 + math.sin(t * math.pi) * 0.25


class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-2.5, 2.5)
        self.vy = random.uniform(-4, -1)
        self.color = color
        self.life = 1.0
        self.decay = 0.06

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.25
        self.life -= self.decay
        return self.life > 0

    def draw(self, screen):
        alpha = int(255 * self.life)
        size = int(5 * self.life)
        if size > 0:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), size)


# ---------------------------- Button Class ----------------------------
class Button:
    def __init__(self, x, y, width, height, text, font, colors, callback):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.colors = colors
        self.callback = callback
        self.hovered = False
        self.click_animation = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered:
                self.click_animation = 0.8
                self.callback()

    def update(self):
        if self.click_animation > 0:
            self.click_animation -= 0.1

    def draw(self, screen):
        scale = 1.0 - self.click_animation * 0.1
        if scale < 0.9:
            scale = 0.9

        color = self.colors["button_hover"] if self.hovered else self.colors["button_bg"]

        # Draw shadow
        shadow_rect = self.rect.inflate(4, 4)
        pygame.draw.rect(screen, (0, 0, 0, 50), shadow_rect, border_radius=12)

        # Draw button
        scaled_width = int(self.rect.width * scale)
        scaled_height = int(self.rect.height * scale)
        scaled_x = self.rect.x + (self.rect.width - scaled_width) // 2
        scaled_y = self.rect.y + (self.rect.height - scaled_height) // 2
        scaled_rect = pygame.Rect(scaled_x, scaled_y, scaled_width, scaled_height)

        pygame.draw.rect(screen, color, scaled_rect, border_radius=10)
        pygame.draw.rect(screen, self.colors["accent"], scaled_rect, 2, border_radius=10)

        text_surface = self.font.render(self.text, True, self.colors["button_fg"])
        text_rect = text_surface.get_rect(center=scaled_rect.center)
        screen.blit(text_surface, text_rect)


# ---------------------------- Settings Window ----------------------------
class SettingsWindow:
    def __init__(self, db, colors):
        self.db = db
        self.colors = colors
        self.visible = False
        self.theme_name = db.get_setting('theme', 'dark')
        self.buttons = []
        self._create_buttons()

    def _create_buttons(self):
        self.buttons = []
        btn_width = 180
        btn_height = 45
        center_x = SCREEN_WIDTH // 2

        self.buttons.append(Button(center_x - btn_width // 2, 340, btn_width, btn_height,
                                   "Dark Theme", pygame.font.Font(None, 28), self.colors,
                                   lambda: self._set_theme("dark")))
        self.buttons.append(Button(center_x - btn_width // 2, 400, btn_width, btn_height,
                                   "Light Theme", pygame.font.Font(None, 28), self.colors,
                                   lambda: self._set_theme("light")))
        self.buttons.append(Button(center_x - 50, 480, 100, 40,
                                   "Close", pygame.font.Font(None, 26), self.colors,
                                   self.hide))

    def _set_theme(self, theme):
        self.theme_name = theme
        self.db.set_setting('theme', theme)
        self.colors.update(COLORS[theme])

    def show(self):
        self.visible = True

    def hide(self):
        self.visible = False

    def handle_event(self, event):
        if not self.visible:
            return False
        for button in self.buttons:
            button.handle_event(event)
        return True

    def update(self):
        for button in self.buttons:
            button.update()

    def draw(self, screen):
        if not self.visible:
            return

        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        # Settings panel
        panel_width = 350
        panel_height = 320
        panel_x = (SCREEN_WIDTH - panel_width) // 2
        panel_y = (SCREEN_HEIGHT - panel_height) // 2

        pygame.draw.rect(screen, self.colors["panel"],
                         (panel_x, panel_y, panel_width, panel_height), border_radius=20)
        pygame.draw.rect(screen, self.colors["accent"],
                         (panel_x, panel_y, panel_width, panel_height), 3, border_radius=20)

        # Title
        title_font = pygame.font.Font(None, 42)
        title = title_font.render("Settings", True, self.colors["text"])
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, panel_y + 55))
        screen.blit(title, title_rect)

        # Current theme indicator
        current_font = pygame.font.Font(None, 22)
        current_text = current_font.render(f"Current: {self.theme_name.upper()} Theme",
                                           True, self.colors["muted"])
        current_rect = current_text.get_rect(center=(SCREEN_WIDTH // 2, panel_y + 110))
        screen.blit(current_text, current_rect)

        # Draw buttons
        for button in self.buttons:
            button.draw(screen)


# ---------------------------- Game Board ----------------------------
class GameBoard:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("2048 Modern Edition")
        self.clock = pygame.time.Clock()

        self.db = DatabaseManager()
        self.theme_name = self.db.get_setting('theme', 'dark')
        self.colors = COLORS[self.theme_name].copy()

        # Fonts
        self.title_font = pygame.font.Font(None, 60)
        self.score_font = pygame.font.Font(None, 40)
        self.value_font = pygame.font.Font(None, 44)
        self.button_font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 24)

        # Game state
        self.current_screen = "menu"
        self.size = 4
        self.mode = "classic"
        self.challenge_seconds = 120
        self.time_spin = 120  # Added missing attribute
        self.win_target = 2048
        self.board = None
        self.score = 0
        self.best_score = 0
        self.game_over_flag = False
        self.win_achieved = False
        self.undo_stack = []

        # Timer
        self.start_time = None
        self.time_left = 0
        self.timer_running = False

        # Animations
        self.move_animations: List[TileMoveAnimation] = []
        self.spawn_animations: List[TileSpawnAnimation] = []
        self.merge_animations: List[TileMergeAnimation] = []
        self.particles: List[Particle] = []

        # UI
        self.menu_buttons = []
        self.setup_buttons = []
        self.game_buttons = []
        self.settings_window = SettingsWindow(self.db, self.colors)
        self.show_setup_ui = False
        self.setup_interaction = None

        self._create_menu_buttons()
        self._load_best_score()
        self.running = True

    def _load_best_score(self):
        save = self.db.load_game()
        if save:
            self.best_score = save.get('best_score', 0)

    def _create_menu_buttons(self):
        self.menu_buttons = []
        btn_width, btn_height = 220, 50
        start_x = (SCREEN_WIDTH - btn_width) // 2

        self.menu_buttons.append(Button(start_x, 280, btn_width, btn_height,
                                        "New Game", self.button_font, self.colors, self._new_game_setup))
        self.menu_buttons.append(Button(start_x, 350, btn_width, btn_height,
                                        "Continue", self.button_font, self.colors, self._continue_game))
        self.menu_buttons.append(Button(start_x, 420, btn_width, btn_height,
                                        "Settings", self.button_font, self.colors, self._open_settings))
        self.menu_buttons.append(Button(start_x, 490, btn_width, btn_height,
                                        "Exit", self.button_font, self.colors, self._exit_game))

    def _create_setup_buttons(self):
        self.setup_buttons = []
        btn_width, btn_height = 160, 45
        start_x = (SCREEN_WIDTH - btn_width) // 2

        self.setup_buttons.append(Button(start_x, 520, btn_width, btn_height,
                                         "Start Game", self.button_font, self.colors, self._start_game))
        self.setup_buttons.append(Button(start_x, 585, 100, 40,
                                         "Back", self.small_font, self.colors, self._back_to_menu))

    def _create_game_buttons(self):
        # Buttons at the top of the game screen
        self.game_buttons = []
        y_pos = 20
        btn_width = 80
        spacing = 15
        start_x = SCREEN_WIDTH - (btn_width * 3 + spacing * 2) - 15

        self.game_buttons.append(Button(start_x, y_pos, btn_width, 35,
                                        "Exit", self.small_font, self.colors, self._exit_to_menu))
        self.game_buttons.append(Button(start_x + btn_width + spacing, y_pos, btn_width, 35,
                                        "Save", self.small_font, self.colors, self._save_and_exit))
        self.game_buttons.append(Button(start_x + (btn_width + spacing) * 2, y_pos, btn_width, 35,
                                        "Undo", self.small_font, self.colors, self._undo_move))

    def _open_settings(self):
        self.settings_window.show()

    def _new_game_setup(self):
        self.current_screen = "setup"
        self.show_setup_ui = True
        self._create_setup_buttons()

    def _continue_game(self):
        save_data = self.db.load_game()
        if save_data:
            self._load_continue_data(save_data)
            self.current_screen = "game"
            self._create_game_buttons()
            self._start_timer()
        else:
            self._show_message("No saved game found!")

    def _exit_game(self):
        self.running = False

    def _back_to_menu(self):
        self.current_screen = "menu"
        self.show_setup_ui = False
        self._create_menu_buttons()

    def _exit_to_menu(self):
        if self.timer_running:
            self.timer_running = False
        self.current_screen = "menu"
        self._create_menu_buttons()

    def _save_and_exit(self):
        self._save_game()
        self._exit_to_menu()

    def _load_continue_data(self, data):
        self.size = data['size']
        self.mode = data['mode']
        self.win_target = WIN_TARGETS.get(self.size, 2048)
        self.board = data['board']
        self.score = data['score']
        self.best_score = data.get('best_score', 0)
        self.time_left = data.get('time_left', 0)
        self.challenge_seconds = self.time_left if self.mode == "challenge" else 120
        self.time_spin = self.challenge_seconds
        self.game_over_flag = False
        self.win_achieved = False
        self.undo_stack = []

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

    def _start_game(self):
        self.game_over_flag = False
        self.win_achieved = False
        self.score = 0
        self.undo_stack = []
        self.board = [[0] * self.size for _ in range(self.size)]
        self.win_target = WIN_TARGETS.get(self.size, 2048)

        self._spawn_tile()
        self._spawn_tile()

        self.challenge_seconds = self.time_spin
        if self.mode == "challenge":
            self.time_left = self.challenge_seconds
            self._start_timer()

        self.current_screen = "game"
        self.show_setup_ui = False
        self._create_game_buttons()

    def _start_timer(self):
        if self.mode == "challenge":
            self.start_time = pygame.time.get_ticks()
            self.timer_running = True

    def _update_timer(self):
        if not self.timer_running or self.game_over_flag:
            return

        now = pygame.time.get_ticks()
        elapsed = (now - self.start_time) // 1000
        self.time_left = max(0, self.challenge_seconds - elapsed)

        if self.time_left <= 0:
            self.timer_running = False
            self.game_over("Time's up!")
            return True
        return False

    def _spawn_tile(self):
        empties = [(r, c) for r in range(self.size) for c in range(self.size) if self.board[r][c] == 0]
        if empties:
            r, c = random.choice(empties)
            value = random.choice([2, 2, 2, 4])
            self.board[r][c] = value
            self.spawn_animations.append(TileSpawnAnimation(r, c))

    def _add_particles(self, x, y, color):
        for _ in range(6):
            self.particles.append(Particle(x, y, color))

    def _move_board(self, direction):
        size = self.size
        gained = 0
        new_board = [[0] * size for _ in range(size)]
        move_positions = []

        def compress_and_merge(line, row_idx, is_row=True):
            nonlocal gained, move_positions
            original_positions = []
            temp_line = []
            for i, val in enumerate(line):
                if val != 0:
                    temp_line.append(val)
                    original_positions.append(i)

            merged_vals = []
            merged_positions = []
            i = 0
            while i < len(temp_line):
                if i + 1 < len(temp_line) and temp_line[i] == temp_line[i + 1]:
                    merged_vals.append(temp_line[i] * 2)
                    merged_positions.append(original_positions[i])
                    gained += temp_line[i] * 2
                    i += 2
                else:
                    merged_vals.append(temp_line[i])
                    merged_positions.append(original_positions[i])
                    i += 1

            merged_vals += [0] * (size - len(merged_vals))
            merged_positions += [-1] * (size - len(merged_positions))

            for idx, val in enumerate(merged_vals):
                if val != 0 and merged_positions[idx] != -1 and merged_positions[idx] != idx:
                    if is_row:
                        move_positions.append((row_idx, idx, row_idx, merged_positions[idx]))
                    else:
                        move_positions.append((idx, row_idx, merged_positions[idx], row_idx))

            return merged_vals

        if direction == "left":
            for r in range(size):
                new_board[r] = compress_and_merge(self.board[r], r, True)
        elif direction == "right":
            for r in range(size):
                rev = self.board[r][::-1]
                merged = compress_and_merge(rev, r, True)
                new_board[r] = merged[::-1]
        elif direction == "up":
            for c in range(size):
                col = [self.board[r][c] for r in range(size)]
                merged = compress_and_merge(col, c, False)
                for r in range(size):
                    new_board[r][c] = merged[r]
        elif direction == "down":
            for c in range(size):
                col = [self.board[r][c] for r in range(size)][::-1]
                merged = compress_and_merge(col, c, False)[::-1]
                for r in range(size):
                    new_board[r][c] = merged[r]

        for sr, sc, er, ec in move_positions:
            if (sr, sc) != (er, ec):
                self.move_animations.append(TileMoveAnimation(er, ec, sr, sc, er, ec))

        return new_board, gained

    def move(self, direction):
        if self.game_over_flag or self.move_animations:
            return False

        self.undo_stack.append(([row[:] for row in self.board], self.score))
        if len(self.undo_stack) > 3:
            self.undo_stack.pop(0)

        old_board = [row[:] for row in self.board]
        new_board, gained = self._move_board(direction)

        if new_board == old_board:
            self.undo_stack.pop()
            return False

        # Add merge particles
        tile_size = self._get_tile_size()[0]
        start_y = 125

        for r in range(self.size):
            for c in range(self.size):
                if new_board[r][c] != old_board[r][c] and new_board[r][c] != 0:
                    old_val = old_board[r][c]
                    if old_val != 0 and new_board[r][c] > old_val:
                        self.merge_animations.append(TileMergeAnimation(r, c, new_board[r][c]))
                        x = BOARD_PADDING + c * (tile_size + TILE_PADDING) + tile_size // 2
                        y = start_y + r * (tile_size + TILE_PADDING) + tile_size // 2
                        color = TILE_STYLES.get(new_board[r][c], DEFAULT_TILE_STYLE)[0]
                        self._add_particles(x, y, color)

        self.board = new_board
        self.score += gained

        if self.score > self.best_score:
            self.best_score = self.score

        self._spawn_tile()

        if not self.win_achieved and self._check_win():
            self.win_achieved = True
            self._show_message(f"Congratulations! You reached {self.win_target}!")

        if not board_has_moves(self.board):
            self.game_over("No moves left!")

        return True

    def _check_win(self):
        for row in self.board:
            if any(val >= self.win_target for val in row):
                return True
        return False

    def game_over(self, reason):
        self.game_over_flag = True
        self.timer_running = False
        self._show_message(f"Game Over!\n{reason}\nFinal Score: {self.score}")

    def _undo_move(self):
        if self.game_over_flag or self.move_animations:
            return
        if not self.undo_stack:
            self._show_message("No moves to undo!")
            return
        prev_board, prev_score = self.undo_stack.pop()
        self.board = prev_board
        self.score = prev_score
        self.move_animations.clear()
        self.spawn_animations.clear()
        self.merge_animations.clear()

    def _show_message(self, message):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        lines = message.split('\n')
        font = pygame.font.Font(None, 30)
        max_width = max([font.render(line, True, self.colors["text"]).get_width() for line in lines])
        box_width = max_width + 60
        box_height = len(lines) * 45 + 80
        box_x = (SCREEN_WIDTH - box_width) // 2
        box_y = (SCREEN_HEIGHT - box_height) // 2

        pygame.draw.rect(self.screen, self.colors["panel"], (box_x, box_y, box_width, box_height), border_radius=15)
        pygame.draw.rect(self.screen, self.colors["accent"], (box_x, box_y, box_width, box_height), 3, border_radius=15)

        for i, line in enumerate(lines):
            text = font.render(line, True, self.colors["text"])
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, box_y + 45 + i * 40))
            self.screen.blit(text, text_rect)

        ok_btn = Button(SCREEN_WIDTH // 2 - 40, box_y + box_height - 50, 80, 35,
                        "OK", self.small_font, self.colors, lambda: None)
        ok_btn.draw(self.screen)

        pygame.display.flip()

        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    waiting = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if ok_btn.hovered:
                        waiting = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE:
                        waiting = False
            ok_btn.update()
            self.clock.tick(FPS)

    def _get_tile_size(self):
        board_width = SCREEN_WIDTH - BOARD_PADDING * 2
        tile_size = (board_width - TILE_PADDING * (self.size - 1)) // self.size
        return tile_size, tile_size

    def _draw(self):
        self.screen.fill(self.colors["bg"])

        if self.current_screen == "menu":
            self._draw_menu()
        elif self.current_screen == "setup":
            self._draw_setup()
        elif self.current_screen == "game":
            self._draw_game()

        self.settings_window.draw(self.screen)

    def _draw_menu(self):
        title = self.title_font.render("2048", True, self.colors["accent"])
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 130))
        self.screen.blit(title, title_rect)

        subtitle = self.small_font.render("The Classic Puzzle Game", True, self.colors["muted"])
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 185))
        self.screen.blit(subtitle, subtitle_rect)

        pygame.draw.line(self.screen, self.colors["accent"],
                         (SCREEN_WIDTH // 2 - 120, 210), (SCREEN_WIDTH // 2 + 120, 210), 2)

        # Show only buttons that should be visible
        continue_visible = self.db.has_save()
        y_offset = 270
        for button in self.menu_buttons:
            if button.text == "Continue" and not continue_visible:
                continue
            button.rect.y = y_offset
            button.draw(self.screen)
            y_offset += 70

    def _draw_setup(self):
        title = self.title_font.render("New Game", True, self.colors["accent"])
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)

        # Board size selection
        size_label = self.button_font.render("Board Size:", True, self.colors["text"])
        size_label_rect = size_label.get_rect(center=(SCREEN_WIDTH // 2, 170))
        self.screen.blit(size_label, size_label_rect)

        size_value = self.score_font.render(f"{self.size}x{self.size}", True, self.colors["accent"])
        size_value_rect = size_value.get_rect(center=(SCREEN_WIDTH // 2, 230))
        self.screen.blit(size_value, size_value_rect)

        # Size buttons
        minus_rect = pygame.Rect(SCREEN_WIDTH // 2 - 60, 215, 35, 35)
        plus_rect = pygame.Rect(SCREEN_WIDTH // 2 + 25, 215, 35, 35)

        pygame.draw.rect(self.screen, self.colors["button_bg"], minus_rect, border_radius=8)
        pygame.draw.rect(self.screen, self.colors["button_bg"], plus_rect, border_radius=8)

        minus_text = self.button_font.render("-", True, self.colors["button_fg"])
        plus_text = self.button_font.render("+", True, self.colors["button_fg"])
        minus_text_rect = minus_text.get_rect(center=minus_rect.center)
        plus_text_rect = plus_text.get_rect(center=plus_rect.center)
        self.screen.blit(minus_text, minus_text_rect)
        self.screen.blit(plus_text, plus_text_rect)

        # Mode selection
        mode_label = self.button_font.render("Game Mode:", True, self.colors["text"])
        mode_label_rect = mode_label.get_rect(center=(SCREEN_WIDTH // 2, 310))
        self.screen.blit(mode_label, mode_label_rect)

        classic_color = self.colors["accent"] if self.mode == "classic" else self.colors["muted"]
        challenge_color = self.colors["accent"] if self.mode == "challenge" else self.colors["muted"]

        classic_rect = pygame.Rect(SCREEN_WIDTH // 2 - 110, 350, 90, 40)
        challenge_rect = pygame.Rect(SCREEN_WIDTH // 2 + 20, 350, 90, 40)

        pygame.draw.rect(self.screen, self.colors["button_bg"], classic_rect, border_radius=8)
        pygame.draw.rect(self.screen, self.colors["button_bg"], challenge_rect, border_radius=8)

        classic_text = self.small_font.render("Classic", True, classic_color)
        challenge_text = self.small_font.render("Challenge", True, challenge_color)
        classic_text_rect = classic_text.get_rect(center=classic_rect.center)
        challenge_text_rect = challenge_text.get_rect(center=challenge_rect.center)
        self.screen.blit(classic_text, classic_text_rect)
        self.screen.blit(challenge_text, challenge_text_rect)

        if self.mode == "challenge":
            time_label = self.small_font.render("Time (seconds):", True, self.colors["text"])
            time_label_rect = time_label.get_rect(center=(SCREEN_WIDTH // 2, 430))
            self.screen.blit(time_label, time_label_rect)

            time_value = self.button_font.render(f"{self.time_spin}", True, self.colors["accent"])
            time_value_rect = time_value.get_rect(center=(SCREEN_WIDTH // 2, 475))
            self.screen.blit(time_value, time_value_rect)

            time_minus_rect = pygame.Rect(SCREEN_WIDTH // 2 - 50, 460, 30, 30)
            time_plus_rect = pygame.Rect(SCREEN_WIDTH // 2 + 20, 460, 30, 30)

            pygame.draw.rect(self.screen, self.colors["button_bg"], time_minus_rect, border_radius=6)
            pygame.draw.rect(self.screen, self.colors["button_bg"], time_plus_rect, border_radius=6)

            minus_time = self.small_font.render("-", True, self.colors["button_fg"])
            plus_time = self.small_font.render("+", True, self.colors["button_fg"])
            minus_time_rect = minus_time.get_rect(center=time_minus_rect.center)
            plus_time_rect = plus_time.get_rect(center=time_plus_rect.center)
            self.screen.blit(minus_time, minus_time_rect)
            self.screen.blit(plus_time, plus_time_rect)

        for button in self.setup_buttons:
            button.draw(self.screen)

        # Handle setup UI clicks
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()[0]

        if mouse_pressed:
            if minus_rect.collidepoint(mouse_pos) and self.size > 3:
                self.size -= 1
                pygame.time.wait(150)
            elif plus_rect.collidepoint(mouse_pos) and self.size < 8:
                self.size += 1
                pygame.time.wait(150)
            elif classic_rect.collidepoint(mouse_pos):
                self.mode = "classic"
                pygame.time.wait(150)
            elif challenge_rect.collidepoint(mouse_pos):
                self.mode = "challenge"
                pygame.time.wait(150)
            elif self.mode == "challenge":
                if time_minus_rect.collidepoint(mouse_pos) and self.time_spin > 15:
                    self.time_spin -= 5
                    pygame.time.wait(150)
                elif time_plus_rect.collidepoint(mouse_pos) and self.time_spin < 600:
                    self.time_spin += 5
                    pygame.time.wait(150)

    def _draw_game(self):
        # Top bar with buttons
        top_bar = pygame.Rect(0, 0, SCREEN_WIDTH, 65)
        pygame.draw.rect(self.screen, self.colors["panel"], top_bar)
        pygame.draw.line(self.screen, self.colors["accent"], (0, 65), (SCREEN_WIDTH, 65), 2)

        # Score display
        score_rect = pygame.Rect(15, 10, 100, 45)
        pygame.draw.rect(self.screen, self.colors["bg"], score_rect, border_radius=8)
        score_label = self.small_font.render("SCORE", True, self.colors["muted"])
        score_label_rect = score_label.get_rect(center=(score_rect.centerx, 22))
        self.screen.blit(score_label, score_label_rect)
        score_value = self.small_font.render(str(self.score), True, self.colors["text"])
        score_value_rect = score_value.get_rect(center=(score_rect.centerx, 45))
        self.screen.blit(score_value, score_value_rect)

        # Best display
        best_rect = pygame.Rect(130, 10, 100, 45)
        pygame.draw.rect(self.screen, self.colors["bg"], best_rect, border_radius=8)
        best_label = self.small_font.render("BEST", True, self.colors["muted"])
        best_label_rect = best_label.get_rect(center=(best_rect.centerx, 22))
        self.screen.blit(best_label, best_label_rect)
        best_value = self.small_font.render(str(self.best_score), True, self.colors["accent"])
        best_value_rect = best_value.get_rect(center=(best_rect.centerx, 45))
        self.screen.blit(best_value, best_value_rect)

        # Timer for challenge mode
        if self.mode == "challenge":
            timer_rect = pygame.Rect(SCREEN_WIDTH // 2 - 60, 10, 120, 45)
            pygame.draw.rect(self.screen, self.colors["bg"], timer_rect, border_radius=8)
            timer_label = self.small_font.render("TIME", True, self.colors["muted"])
            timer_label_rect = timer_label.get_rect(center=(timer_rect.centerx, 22))
            self.screen.blit(timer_label, timer_label_rect)

            minutes = self.time_left // 60
            seconds = self.time_left % 60
            time_color = self.colors["accent2"] if self.time_left > 10 else self.colors["warning"]
            timer_value = self.small_font.render(f"{minutes:02d}:{seconds:02d}", True, time_color)
            timer_value_rect = timer_value.get_rect(center=(timer_rect.centerx, 45))
            self.screen.blit(timer_value, timer_value_rect)

        # Mode label
        mode_text = "CLASSIC" if self.mode == "classic" else "CHALLENGE"
        mode_label = self.small_font.render(mode_text, True, self.colors["muted"])
        mode_label_rect = mode_label.get_rect(center=(SCREEN_WIDTH // 2, 88))
        self.screen.blit(mode_label, mode_label_rect)

        # Board background
        board_bg = pygame.Rect(BOARD_PADDING - 8, 110,
                               SCREEN_WIDTH - BOARD_PADDING * 2 + 16,
                               SCREEN_HEIGHT - 160)
        pygame.draw.rect(self.screen, self.colors["panel"], board_bg, border_radius=15)

        # Draw tiles
        self._draw_tiles()

        # Draw top buttons
        for button in self.game_buttons:
            button.draw(self.screen)

        # Game over overlay
        if self.game_over_flag:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))

            game_over_text = self.title_font.render("GAME OVER", True, self.colors["warning"])
            game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60))
            self.screen.blit(game_over_text, game_over_rect)

            final_score = self.score_font.render(f"Score: {self.score}", True, self.colors["text"])
            final_score_rect = final_score.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(final_score, final_score_rect)

    def _draw_tiles(self):
        tile_size, _ = self._get_tile_size()
        start_x = BOARD_PADDING
        start_y = 125

        # Update animations
        for anim in self.move_animations[:]:
            if anim.update():
                self.move_animations.remove(anim)
        for anim in self.spawn_animations[:]:
            if anim.update():
                self.spawn_animations.remove(anim)
        for anim in self.merge_animations[:]:
            if anim.update():
                self.merge_animations.remove(anim)
        for particle in self.particles[:]:
            if not particle.update():
                self.particles.remove(particle)

        # Draw particles
        for particle in self.particles:
            particle.draw(self.screen)

        # Draw empty cells background
        for r in range(self.size):
            for c in range(self.size):
                x = start_x + c * (tile_size + TILE_PADDING)
                y = start_y + r * (tile_size + TILE_PADDING)
                pygame.draw.rect(self.screen, self.colors["empty_cell"],
                                 (x, y, tile_size, tile_size), border_radius=int(tile_size * 0.1))

        # Draw tiles with animations
        for r in range(self.size):
            for c in range(self.size):
                val = self.board[r][c]
                if val == 0:
                    continue

                is_moving = False
                move_x, move_y = start_x + c * (tile_size + TILE_PADDING), start_y + r * (tile_size + TILE_PADDING)
                scale = 1.0

                for anim in self.move_animations:
                    if anim.row == r and anim.col == c:
                        move_x, move_y, scale = anim.get_position(start_x, start_y, tile_size, TILE_PADDING)
                        is_moving = True
                        break

                if not is_moving:
                    for anim in self.spawn_animations:
                        if anim.row == r and anim.col == c:
                            scale = anim.get_scale()
                            break

                    for anim in self.merge_animations:
                        if anim.row == r and anim.col == c:
                            scale = anim.get_scale()
                            break

                scaled_size = int(tile_size * scale)
                scaled_x = move_x + (tile_size - scaled_size) // 2
                scaled_y = move_y + (tile_size - scaled_size) // 2

                bg_color = TILE_STYLES.get(val, DEFAULT_TILE_STYLE)[0]
                text_color = TILE_STYLES.get(val, DEFAULT_TILE_STYLE)[1]

                pygame.draw.rect(self.screen, bg_color,
                                 (scaled_x, scaled_y, scaled_size, scaled_size),
                                 border_radius=int(scaled_size * 0.1))

                font_size = 44 if val < 100 else 36 if val < 1000 else 28
                font = pygame.font.Font(None, font_size)
                text = font.render(str(val), True, text_color)
                text_rect = text.get_rect(center=(move_x + tile_size // 2, move_y + tile_size // 2))
                self.screen.blit(text, text_rect)

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                elif event.type == pygame.KEYDOWN:
                    if self.current_screen == "game" and not self.game_over_flag and not self.move_animations:
                        if event.key == pygame.K_UP:
                            self.move("up")
                        elif event.key == pygame.K_DOWN:
                            self.move("down")
                        elif event.key == pygame.K_LEFT:
                            self.move("left")
                        elif event.key == pygame.K_RIGHT:
                            self.move("right")

                # Handle menu buttons
                if self.current_screen == "menu":
                    for button in self.menu_buttons:
                        button.handle_event(event)

                # Handle game buttons
                if self.current_screen == "game":
                    for button in self.game_buttons:
                        button.handle_event(event)

                # Handle settings - blocks other input when visible
                if self.settings_window.visible:
                    self.settings_window.handle_event(event)
                elif self.current_screen == "setup":
                    for button in self.setup_buttons:
                        button.handle_event(event)

            # Update buttons
            for button in self.menu_buttons:
                button.update()
            for button in self.game_buttons:
                button.update()
            for button in self.setup_buttons:
                button.update()
            self.settings_window.update()

            # Update timer
            if self.current_screen == "game" and self.timer_running:
                self._update_timer()

            self._draw()
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()


if __name__ == "__main__":
    game = GameBoard()
    game.run()