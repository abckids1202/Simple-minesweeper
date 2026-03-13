import pygame 
import sys
import random

GRID_SIZE = 10  
MINE_COUNT = 15
CELL_SIZE = 40
WINDOW_WIDTH = GRID_SIZE * CELL_SIZE
WINDOW_HEIGHT = GRID_SIZE * CELL_SIZE + 50  

GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 128, 0)
LIGHT_BLUE = (173, 216, 230)

NUMBER_COLORS = {1: BLUE, 2: GREEN, 3: RED, 4: (0, 0, 128),5: (128, 0, 0), 6: (0, 128, 128), 7: BLACK, 8: DARK_GRAY}

class Cell:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.is_mine = False
        self.is_flagged = False
        self.is_revealed = False
        self.neighbor_mines = 0

class Minesweeper:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Minesweeper")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.SysFont(None, 36)
        self.font_small = pygame.font.SysFont(None, 24)
        
        self.grid = [[Cell(x, y) for y in range(GRID_SIZE)] for x in range(GRID_SIZE)]
        self.game_state = "playing" 
        self.first_click = True
        self.reset_button = pygame.Rect(WINDOW_HEIGHT // 2 - 50, WINDOW_HEIGHT - 45, 100, 35)
    
    def place_mines(self, first_click_x, first_click_y):
        mines_placed = 0

        all_positions = [(x, y) for x in range(GRID_SIZE) for y in range(GRID_SIZE)]
        
        safe_zone = set()
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                nx, ny = first_click_x + dx, first_click_y + dy
                if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE:
                    safe_zone.add((nx, ny))
        
        available_positions = list(set(all_positions) - safe_zone)
        mine_positions = random.sample(available_positions,  MINE_COUNT)

        for x, y in mine_positions:
            self.grid[x][y].is_mine = True
    
    def calculate_neighbor_mines(self):
        for x in range(GRID_SIZE):
            for y in range(GRID_SIZE):
                if not self.grid[x][y].is_mine:
                    count = 0
                    for dx in [-1, 0, 1]:
                        for dy in [-1, 0, 1]:
                            if dx == 0 and dy == 0:
                                continue
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE:
                                if self.grid[nx][ny].is_mine:
                                    count += 1
                    self.grid[x][y].neighbor_mines = count
    
    def handle_click(self, pos, button):
        x, y = pos[0] // CELL_SIZE, pos[1] // CELL_SIZE

        if self.reset_button.collidepoint(pos):
            self.__init__()
            return
        
        if self.game_state != "playing":
            return
        
        if not (0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE):
            return
        
        cell = self.grid[x][y]

        if button == 1 and not cell.is_flagged:
            if self.first_click:
                self.first_click = False
                self.place_mines(x, y)
                self.calculate_neighbor_mines()
            self.reveal_cell(x, y)
        
        elif button == 3 and not cell.is_revealed:
            cell.is_flagged = not cell.is_flagged
    
    def reveal_cell(self, x, y):
        cell = self.grid[x][y]

        if cell.is_revealed or cell.is_flagged:
            return

        cell.is_revealed = True

        if cell.is_mine:
            self.game_state = "lost"
            for row in self.grid:
                for c in row:
                    if c.is_mine:
                        c.is_revealed = True
        elif cell.neighbor_mines == 0:
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE:
                        self.reveal_cell(nx, ny)
        
        self.check_win()
    
    def check_win(self):
        for row in self.grid:
            for cell in row:
                if not cell.is_mine and not cell.is_revealed:
                    return

        self.game_state = "won"
    
    def draw(self):
        self.screen.fill(BLACK)
        
        for x in range(GRID_SIZE):
            for y in range(GRID_SIZE):
                cell = self.grid[x][y]
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                
                if cell.is_revealed:
                    if cell.is_mine:
                        pygame.draw.rect(self.screen, RED, rect)
                        pygame.draw.circle(self.screen, BLACK, rect.center, CELL_SIZE // 4)
                    else:
                        pygame.draw.rect(self.screen, WHITE, rect)
                        if cell.neighbor_mines > 0:
                            text = self.font_large.render(str(cell.neighbor_mines), True, NUMBER_COLORS[cell.neighbor_mines])
                    text_rect = text.get_rect(center=rect.center)
                    self.screen.blit(text, text_rect)
                else:
                    pygame.draw.rect(self.screen, GRAY, rect)
                    if cell.is_flagged:
                        flag_points = [
                            (rect.left + 10, rect.top + 10),
                            (rect.right - 10, rect.top + CELL_SIZE // 2),
                            (rect.left + 10, rect.bottom - 10)
                        ]
                        pygame.draw.polygon(self.screen, RED, flag_points)
                
                pygame.draw.rect(self.screen, BLACK, rect, 1)

        pygame.draw.rect(self.screen, DARK_GRAY, self.reset_button)
        reset_text = self.font_small.render("RESET", True, WHITE)
        reset_text_rect = reset_text.get_rect(center=self.reset_button.center)
        self.screen.blit(reset_text, reset_text_rect)

        message = ""
        if self.game_state == "won":
            message = "You Win! :)"
        elif self.game_state == "lost":
            message = "Game Over! :("
        
        if message:
            text = self.font_large.render(message, True, WHITE)
            text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 15))
            pygame.draw.rect(self.screen, BLACK, text_rect.inflate(20, 10)) 
            self.screen.blit(text, text_rect)

        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos, event.button)
            
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Minesweeper()
    game.run()