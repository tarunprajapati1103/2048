"""
2048 Game - Professional Edition
Author: Refactored for Production
Python 3.8+ | Pygame 2.x
"""

import random
import sys
import pygame

# ──────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────
WINDOW_W = 520
WINDOW_H = 620
GRID_SIZE = 4
GRID_PADDING = 12
TILE_PADDING = 8
CORNER_RADIUS = 6
FPS = 60

COLORS = {
    "background":    (250, 248, 239),
    "grid_bg":       (187, 173, 160),
    "header_text":   (119, 110, 101),
    "score_bg":      (187, 173, 160),
    "score_text":    (249, 246, 242),
    "label_text":    (249, 246, 242),
    "overlay":       (238, 228, 218, 180),
    "msg_title":     (119, 110, 101),
    "msg_body":      (119, 110, 101),
}

TILE_COLORS: dict[int, tuple[int, int, int]] = {
    0:    (205, 193, 180),
    2:    (238, 228, 218),
    4:    (237, 224, 200),
    8:    (242, 177, 121),
    16:   (245, 149,  99),
    32:   (246, 124,  95),
    64:   (246,  94,  59),
    128:  (237, 207, 114),
    256:  (237, 204,  97),
    512:  (237, 200,  80),
    1024: (237, 197,  63),
    2048: (237, 194,  46),
}
TILE_TEXT_DARK  = (119, 110, 101)
TILE_TEXT_LIGHT = (249, 246, 242)
TILE_TEXT_THRESHOLD = 4          # values < threshold → dark text


# ──────────────────────────────────────────
# GRID LOGIC
# ──────────────────────────────────────────
class Grid:
    """Pure game-logic layer — no rendering."""

    def __init__(self, size: int = GRID_SIZE) -> None:
        self.size = size
        self.cells: list[list[int]] = [[0] * size for _ in range(size)]
        self.score: int = 0

    # ── tile spawning ──────────────────────
    def spawn_tile(self) -> None:
        empty = [(r, c) for r in range(self.size)
                         for c in range(self.size)
                         if self.cells[r][c] == 0]
        if empty:
            r, c = random.choice(empty)
            self.cells[r][c] = 2 if random.random() < 0.9 else 4

    # ── movement helpers ───────────────────
    @staticmethod
    def _slide(row: list[int]) -> tuple[list[int], int]:
        """Slide and merge a single row leftward. Returns (new_row, delta_score)."""
        tiles = [v for v in row if v != 0]
        merged: list[int] = []
        delta = 0
        skip = False
        for i, val in enumerate(tiles):
            if skip:
                skip = False
                continue
            if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
                combined = val * 2
                merged.append(combined)
                delta += combined
                skip = True
            else:
                merged.append(val)
        padded = merged + [0] * (len(row) - len(merged))
        return padded, delta

    def move(self, direction: str) -> bool:
        """Apply a move. Returns True if the board changed."""
        original = [row[:] for row in self.cells]

        if direction == "left":
            for r in range(self.size):
                self.cells[r], d = self._slide(self.cells[r])
                self.score += d

        elif direction == "right":
            for r in range(self.size):
                rev, d = self._slide(self.cells[r][::-1])
                self.cells[r] = rev[::-1]
                self.score += d

        elif direction == "up":
            for c in range(self.size):
                col = [self.cells[r][c] for r in range(self.size)]
                new_col, d = self._slide(col)
                for r in range(self.size):
                    self.cells[r][c] = new_col[r]
                self.score += d

        elif direction == "down":
            for c in range(self.size):
                col = [self.cells[r][c] for r in range(self.size)][::-1]
                new_col, d = self._slide(col)
                new_col = new_col[::-1]
                for r in range(self.size):
                    self.cells[r][c] = new_col[r]
                self.score += d

        changed = self.cells != original
        if changed:
            self.spawn_tile()
        return changed

    # ── game state checks ──────────────────
    def has_won(self) -> bool:
        return any(self.cells[r][c] == 2048
                   for r in range(self.size) for c in range(self.size))

    def is_over(self) -> bool:
        if any(self.cells[r][c] == 0
               for r in range(self.size) for c in range(self.size)):
            return False
        for r in range(self.size):
            for c in range(self.size):
                v = self.cells[r][c]
                if (c + 1 < self.size and v == self.cells[r][c + 1]) or \
                   (r + 1 < self.size and v == self.cells[r + 1][c]):
                    return False
        return True

    def reset(self) -> None:
        self.cells = [[0] * self.size for _ in range(self.size)]
        self.score = 0
        self.spawn_tile()
        self.spawn_tile()


# ──────────────────────────────────────────
# RENDERER
# ──────────────────────────────────────────
class Renderer:
    """Handles all drawing — separated from game logic."""

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font_title   = pygame.font.SysFont("Arial Rounded MT Bold", 48, bold=True)
        self.font_score   = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_label   = pygame.font.SysFont("Arial", 13, bold=True)
        self.font_tile_lg = pygame.font.SysFont("Arial Rounded MT Bold", 42, bold=True)
        self.font_tile_md = pygame.font.SysFont("Arial Rounded MT Bold", 34, bold=True)
        self.font_tile_sm = pygame.font.SysFont("Arial Rounded MT Bold", 26, bold=True)
        self.font_msg_big = pygame.font.SysFont("Arial Rounded MT Bold", 52, bold=True)
        self.font_msg_sm  = pygame.font.SysFont("Arial", 20)

        # Pre-compute grid geometry
        grid_area = WINDOW_W - 2 * GRID_PADDING
        self.cell_size = (grid_area - (GRID_SIZE + 1) * TILE_PADDING) // GRID_SIZE
        self.grid_top  = 100   # y-offset where the grid starts

    # ── helpers ────────────────────────────
    def _tile_font(self, value: int) -> pygame.font.Font:
        if value < 100:
            return self.font_tile_lg
        if value < 1000:
            return self.font_tile_md
        return self.font_tile_sm

    def _tile_color(self, value: int) -> tuple[int, int, int]:
        return TILE_COLORS.get(value, (60, 58, 50))

    def _tile_text_color(self, value: int) -> tuple[int, int, int]:
        return TILE_TEXT_DARK if value <= TILE_TEXT_THRESHOLD else TILE_TEXT_LIGHT

    def _cell_rect(self, row: int, col: int) -> pygame.Rect:
        x = GRID_PADDING + (col + 1) * TILE_PADDING + col * self.cell_size
        y = self.grid_top + TILE_PADDING + row * (self.cell_size + TILE_PADDING)
        return pygame.Rect(x, y, self.cell_size, self.cell_size)

    def _draw_rounded_rect(self, color: tuple, rect: pygame.Rect,
                            radius: int = CORNER_RADIUS) -> None:
        pygame.draw.rect(self.screen, color, rect, border_radius=radius)

    # ── score box ─────────────────────────
    def _draw_score_box(self, label: str, value: int, x: int, y: int, w: int) -> None:
        box = pygame.Rect(x, y, w, 52)
        self._draw_rounded_rect(COLORS["score_bg"], box, 6)
        lbl = self.font_label.render(label, True, COLORS["label_text"])
        val = self.font_score.render(str(value), True, COLORS["score_text"])
        self.screen.blit(lbl, lbl.get_rect(centerx=box.centerx, top=box.top + 6))
        self.screen.blit(val, val.get_rect(centerx=box.centerx, top=box.top + 24))

    # ── public draw method ─────────────────
    def draw(self, grid: Grid, high_score: int,
             won: bool = False, over: bool = False) -> None:
        self.screen.fill(COLORS["background"])
        self._draw_header(grid.score, high_score)
        self._draw_grid(grid)
        if over:
            self._draw_overlay("Game Over!", f"Score: {grid.score}", retry=True)
        elif won:
            self._draw_overlay("You Win! 🎉", f"Score: {grid.score}", retry=True)

    # ── header (title + scores) ────────────
    def _draw_header(self, score: int, high_score: int) -> None:
        title = self.font_title.render("2048", True, COLORS["header_text"])
        self.screen.blit(title, (GRID_PADDING, 22))

        box_w = 100
        gap   = 8
        x2 = WINDOW_W - GRID_PADDING - box_w
        x1 = x2 - box_w - gap
        self._draw_score_box("BEST",  high_score, x2, 18, box_w)
        self._draw_score_box("SCORE", score,      x1, 18, box_w)

    # ── grid background + tiles ────────────
    def _draw_grid(self, grid: Grid) -> None:
        grid_h = TILE_PADDING + GRID_SIZE * (self.cell_size + TILE_PADDING)
        grid_rect = pygame.Rect(GRID_PADDING, self.grid_top,
                                WINDOW_W - 2 * GRID_PADDING, grid_h)
        self._draw_rounded_rect(COLORS["grid_bg"], grid_rect, 8)

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                rect  = self._cell_rect(r, c)
                value = grid.cells[r][c]
                self._draw_rounded_rect(self._tile_color(value), rect)
                if value:
                    fnt  = self._tile_font(value)
                    text = fnt.render(str(value), True, self._tile_text_color(value))
                    self.screen.blit(text, text.get_rect(center=rect.center))

    # ── overlay (win / game over) ──────────
    def _draw_overlay(self, title: str, subtitle: str, retry: bool = True) -> None:
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((238, 228, 218, 185))
        self.screen.blit(overlay, (0, 0))

        cx = WINDOW_W // 2
        cy = WINDOW_H // 2

        t1 = self.font_msg_big.render(title, True, COLORS["msg_title"])
        self.screen.blit(t1, t1.get_rect(center=(cx, cy - 40)))

        t2 = self.font_msg_sm.render(subtitle, True, COLORS["msg_body"])
        self.screen.blit(t2, t2.get_rect(center=(cx, cy + 20)))

        if retry:
            hint = self.font_msg_sm.render("Press  R  to restart", True, COLORS["msg_body"])
            self.screen.blit(hint, hint.get_rect(center=(cx, cy + 60)))


# ──────────────────────────────────────────
# INPUT HANDLER
# ──────────────────────────────────────────
KEY_MAP: dict[int, str] = {
    pygame.K_LEFT:  "left",
    pygame.K_RIGHT: "right",
    pygame.K_UP:    "up",
    pygame.K_DOWN:  "down",
    pygame.K_a:     "left",
    pygame.K_d:     "right",
    pygame.K_w:     "up",
    pygame.K_s:     "down",
}


# ──────────────────────────────────────────
# GAME CONTROLLER
# ──────────────────────────────────────────
class Game:
    """Wires together Grid, Renderer, and event loop."""

    def __init__(self) -> None:
        pygame.init()
        self.screen  = pygame.display.set_mode((WINDOW_W, WINDOW_H))
        pygame.display.set_caption("2048")
        self.clock     = pygame.time.Clock()
        self.renderer  = Renderer(self.screen)
        self.grid      = Grid()
        self.high_score: int = 0
        self.won        = False
        self.over       = False
        self.grid.reset()

    def _new_game(self) -> None:
        self.grid.reset()
        self.won  = False
        self.over = False

    def _handle_move(self, direction: str) -> None:
        if self.over or self.won:
            return
        self.grid.move(direction)
        if self.grid.score > self.high_score:
            self.high_score = self.grid.score
        if self.grid.has_won():
            self.won = True
        elif self.grid.is_over():
            self.over = True

    def run(self) -> None:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self._new_game()
                    elif event.key in KEY_MAP and not (self.won or self.over):
                        self._handle_move(KEY_MAP[event.key])

            self.renderer.draw(self.grid, self.high_score, self.won, self.over)
            pygame.display.flip()
            self.clock.tick(FPS)


# ──────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────
if __name__ == "__main__":
    Game().run()