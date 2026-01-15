import pygame
from random import choice, randint
import time

RES = WIDTH, HEIGHT = 1200, 900
TILE = 50
cols, rows = WIDTH // TILE, HEIGHT // TILE

pygame.init()
sc = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = sc.get_size()
cols, rows = WIDTH // TILE, HEIGHT // TILE
clock = pygame.time.Clock()


class Cell:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.walls = {'top': True, 'right': True, 'bottom': True, 'left': True}
        self.visited = False

    def draw_current_cell(self):
        x, y = self.x * TILE, self.y * TILE
        pygame.draw.rect(sc, pygame.Color('#f70067'), (x + 2, y + 2, TILE - 2, TILE - 2))

    def draw(self):
        x, y = self.x * TILE, self.y * TILE
        if self.visited:
            pygame.draw.rect(sc, pygame.Color('#1e1e1e'), (x, y, TILE, TILE))
        if self.walls['top']:
            pygame.draw.line(sc, pygame.Color('#1e4f5b'), (x, y), (x + TILE, y), 3)
        if self.walls['right']:
            pygame.draw.line(sc, pygame.Color('#1e4f5b'), (x + TILE, y), (x + TILE, y + TILE), 3)
        if self.walls['bottom']:
            pygame.draw.line(sc, pygame.Color('#1e4f5b'), (x + TILE, y + TILE), (x, y + TILE), 3)
        if self.walls['left']:
            pygame.draw.line(sc, pygame.Color('#1e4f5b'), (x, y + TILE), (x, y), 3)

    def draw_endpoint(self):
        x, y = self.x * TILE, self.y * TILE
        pygame.draw.rect(sc, pygame.Color('green'), (x + 2, y + 2, TILE - 2, TILE - 2))

    def check_cell(self, x, y):
        find_index = lambda x, y: x + y * cols
        if x < 0 or x > cols - 1 or y < 0 or y > rows - 1:
            return False
        return grid_cells[find_index(x, y)]

    def check_neighbors(self):
        neighbors = []
        top = self.check_cell(self.x, self.y - 1)
        right = self.check_cell(self.x + 1, self.y)
        bottom = self.check_cell(self.x, self.y + 1)
        left = self.check_cell(self.x - 1, self.y)
        if top and not top.visited:
            neighbors.append(top)
        if right and not right.visited:
            neighbors.append(right)
        if bottom and not bottom.visited:
            neighbors.append(bottom)
        if left and not left.visited:
            neighbors.append(left)
        return choice(neighbors) if neighbors else False


def remove_walls(current, next):
    dx = current.x - next.x
    if dx == 1:
        current.walls['left'] = False
        next.walls['right'] = False
    elif dx == -1:
        current.walls['right'] = False
        next.walls['left'] = False
    dy = current.y - next.y
    if dy == 1:
        current.walls['top'] = False
        next.walls['bottom'] = False
    elif dy == -1:
        current.walls['bottom'] = False
        next.walls['top'] = False


class Player:
    def __init__(self, start_x, start_y):
        self.x, self.y = start_x, start_y
        self.last_move_time = time.time()
        self.move_delay = 0.2

    def draw(self):
        x, y = self.x * TILE, self.y * TILE
        pygame.draw.rect(sc, pygame.Color('blue'), (x + 10, y + 10, TILE - 20, TILE - 20))

    def move(self, dx, dy):
        current_time = time.time()
        if current_time - self.last_move_time >= self.move_delay:
            next_x, next_y = self.x + dx, self.y + dy
            if 0 <= next_x < cols and 0 <= next_y < rows:
                current = grid_cells[self.y * cols + self.x]
                if (dx == 1 and not current.walls['right']) or \
                   (dx == -1 and not current.walls['left']) or \
                   (dy == 1 and not current.walls['bottom']) or \
                   (dy == -1 and not current.walls['top']):
                    self.x, self.y = next_x, next_y
                    self.last_move_time = current_time


def draw_start_screen():
    sc.fill(pygame.Color('#a6d5e2'))
    font = pygame.font.SysFont('Arial', 72)
    text_surface = font.render('Press Enter to Start', True, pygame.Color('black'))
    text_rect = text_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    sc.blit(text_surface, text_rect)
    pygame.display.flip()


def generate_maze():
    global grid_cells, current_cell, stack, colors, color
    grid_cells = [Cell(col, row) for row in range(rows) for col in range(cols)]
    current_cell = grid_cells[0]
    stack = []
    colors = []
    color = 40
    while True:
        sc.fill(pygame.Color('#a6d5e2'))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                exit()
        [cell.draw() for cell in grid_cells]
        current_cell.visited = True
        current_cell.draw_current_cell()
        [pygame.draw.rect(sc, colors[i],
                          (cell.x * TILE + 2, cell.y * TILE + 2,
                           TILE - 4, TILE - 4), border_radius=8) for i,
         cell in enumerate(stack)]
        next_cell = current_cell.check_neighbors()
        if next_cell:
            next_cell.visited = True
            stack.append(current_cell)
            colors.append((min(color, 255), 0, 103))
            color += 1
            remove_walls(current_cell, next_cell)
            current_cell = next_cell
        elif stack:
            current_cell = stack.pop()
        else:
            break
        pygame.display.flip()
        clock.tick(240)


def get_random_position():
    return randint(0, cols - 1), randint(0, rows - 1)


def draw_time_remaining(time_remaining):
    font = pygame.font.SysFont('Arial', 36)
    text_surface = font.render(f'Time Remaining: {int(time_remaining)}s', True, pygame.Color('pink'))
    sc.blit(text_surface, (10, 10))


def draw_end_screen(time_up, time_taken=None):
    sc.fill(pygame.Color('#a6d5e2'))
    font = pygame.font.SysFont('Arial', 72)
    if time_up:
        text_surface = font.render('Time is up!', True, pygame.Color('black'))
    else:
        text_surface = font.render('Congratulations! You reached the end.', True, pygame.Color('black'))
    text_rect = text_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 100))
    sc.blit(text_surface, text_rect)
    if time_taken is not None:
        time_taken_text = pygame.font.SysFont('Arial', 48).render(f'Time Taken: {int(time_taken)}s', True,
                                                                  pygame.Color('black'))
        time_taken_rect = time_taken_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30))
        sc.blit(time_taken_text, time_taken_rect)
    restart_button = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 20, 200, 50)
    quit_button = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 90, 200, 50)
    pygame.draw.rect(sc, pygame.Color('white'), restart_button)
    pygame.draw.rect(sc, pygame.Color('white'), quit_button)
    restart_text = pygame.font.SysFont('Arial', 48).render('Restart', True, pygame.Color('black'))
    quit_text = pygame.font.SysFont('Arial', 48).render('Quit', True, pygame.Color('black'))
    sc.blit(restart_text, (WIDTH // 2 - 85, HEIGHT // 2 + 20))
    sc.blit(quit_text, (WIDTH // 2 - 55, HEIGHT // 2 + 90))
    pygame.display.flip()
    return restart_button, quit_button


start_screen = True
while start_screen:
    draw_start_screen()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                start_screen = False

generate_maze()

player_start_x, player_start_y = get_random_position()
endpoint_x, endpoint_y = get_random_position()
while (endpoint_x, endpoint_y) == (player_start_x, player_start_y):
    endpoint_x, endpoint_y = get_random_position()

endpoint_cell = grid_cells[endpoint_y * cols + endpoint_x]
player = Player(player_start_x, player_start_y)

time_limit = 120
start_time = time.time()
game_active = True

while game_active:
    sc.fill(pygame.Color('#a6d5e2'))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            exit()
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        player.move(-1, 0)
    if keys[pygame.K_RIGHT]:
        player.move(1, 0)
    if keys[pygame.K_UP]:
        player.move(0, -1)
    if keys[pygame.K_DOWN]:
        player.move(0, 1)
    [cell.draw() for cell in grid_cells]
    endpoint_cell.draw_endpoint()
    player.draw()
    elapsed_time = time.time() - start_time
    time_remaining = time_limit - elapsed_time
    draw_time_remaining(time_remaining)
    if time_remaining <= 0:
        game_active = False
        time_up = True
    elif player.x == endpoint_x and player.y == endpoint_y:
        game_active = False
        time_up = False
        time_taken = elapsed_time
    pygame.display.flip()
    clock.tick(60)

end_screen = True
while end_screen:
    restart_button, quit_button = draw_end_screen(time_up, time_taken if not time_up else None)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            exit()
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            if restart_button.collidepoint(mouse_pos):
                generate_maze()
                player_start_x, player_start_y = get_random_position()
                endpoint_x, endpoint_y = get_random_position()
                while (endpoint_x, endpoint_y) == (player_start_x, player_start_y):
                    endpoint_x, endpoint_y = get_random_position()
                endpoint_cell = grid_cells[endpoint_y * cols + endpoint_x]
                player = Player(player_start_x, player_start_y)
                start_time = time.time()
                game_active = True
                while game_active:
                    sc.fill(pygame.Color('#a6d5e2'))
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            exit()
                    keys = pygame.key.get_pressed()
                    if keys[pygame.K_LEFT]:
                        player.move(-1, 0)
                    if keys[pygame.K_RIGHT]:
                        player.move(1, 0)
                    if keys[pygame.K_UP]:
                        player.move(0, -1)
                    if keys[pygame.K_DOWN]:
                        player.move(0, 1)
                    [cell.draw() for cell in grid_cells]
                    endpoint_cell.draw_endpoint()
                    player.draw()
                    elapsed_time = time.time() - start_time
                    time_remaining = time_limit - elapsed_time
                    draw_time_remaining(time_remaining)
                    if time_remaining <= 0:
                        game_active = False
                        time_up = True
                    elif player.x == endpoint_x and player.y == endpoint_y:
                        game_active = False
                        time_up = False
                        time_taken = elapsed_time
                    pygame.display.flip()
                    clock.tick(120)
            if quit_button.collidepoint(mouse_pos):
                end_screen = False

pygame.quit()
exit()