import pygame
from pathlib import Path
import random
from enum import Enum
from highscoreOOP import save_highscore, load_highscore, reset_highscore



# snake will move this many pixels per step

STEP_SIZE = 50

# size of the Screen
SCREEN_SIZE = (500, 500)

#create 10 rows und columns

COL_COUNT = SCREEN_SIZE[0] // STEP_SIZE
ROW_COUNT = SCREEN_SIZE[1] // STEP_SIZE

# define enum direction 

class Direction(Enum):
    UP = 1
    DOWN = 2
    LEFT = 3
    RIGHT = 4

    @property
    def angle(self):
        # rotateangle of the snake head (image points to the right)
        return {
            Direction.RIGHT: 0,
            Direction.DOWN: -90,
            Direction.LEFT: -180,
            Direction.UP: -270,
        } [self]

    @property
    def delta(self):
        # change of (col, row) for one step
        return {
            Direction.RIGHT: (1, 0),
            Direction.DOWN: (0, 1),
            Direction.LEFT: (-1, 0),
            Direction.UP: (0, -1),
        } [self]

class Snake:
    # Snake: head position, direction, tail segments (all as (col, row) tuples)

    def __init__(self):
        self.head_pos = (3, 0)
        self.direction = Direction.RIGHT
        self.tail = [(2, 0), (1, 0), (0, 0)]

    def new_head_pos(self, direction):
        # return head pos after a step in "direction" + stays at position if wall
        dx, dy = direction.delta
        x, y  = self.head_pos
        new_x, new_y = x + dx, y + dy
        if 0 <= new_x < COL_COUNT and 0 <= new_y < ROW_COUNT:
            return (new_x, new_y)
        return self.head_pos

    def move(self, new_head_pos, grow):
        # moves the head to 'new_head_pos'; tail follows; if grow is True + 1 tail segment
        self.tail.insert(0, self.head_pos)
        if not grow:
            self.tail.pop()
        self.head_pos = new_head_pos

    def bites_itself(self):
        return self.head_pos in self.tail

    def occupied_cells(self):
        return [self.head_pos] + self.tail



class Gem:
    # the gem the snake wants to collect
    def __init__(self, forbidden_cells=()):
        self.pos = (0, 0)
        self.respawn(forbidden_cells)

    def respawn(self, forbidden_cells):
        # puts the gem on a random cell where no snake head or tail is
        free_cells = [
            (col, row)
            for col in range(COL_COUNT)
            for row in range(ROW_COUNT)
            if (col, row) not in forbidden_cells
        ]
        if free_cells:
            self.pos = random.choice(free_cells)



class Game:
    # holds the whole game: window, images, snake, gem, score and the main loop

    def __init__(self):
        pygame.init()
        self.script_path = Path(__file__).parent

        pygame.display.set_icon(pygame.image.load(self.script_path /"img" / "icon.png"))
        pygame.display.set_caption("Snake Game")
        self.screen = pygame.display.set_mode(SCREEN_SIZE)
        self.font = pygame.font.SysFont(None, 24)

        # load images
        self.head_img = self._load_image("snake-head.png")
        self.tail_img = self._load_image("snake-tail.png")
        self.gem_img = self._load_image("gem1.jpg")

        self.snake = Snake()
        self.gem = Gem(self.snake.occupied_cells())
        self.score = 0
        self.highscore = load_highscore() or 0
        self.do_quit = False

    def _load_image(self, filename):
        img = pygame.image.load(self.script_path / "img" / filename)
        return pygame.transform.scale(img, (STEP_SIZE, STEP_SIZE))


    # game logic

    KEY_TO_DIRECTION = {
        pygame.K_RIGHT: Direction.RIGHT,
        pygame.K_LEFT: Direction.LEFT,
        pygame.K_UP: Direction.UP,
        pygame.K_DOWN: Direction.DOWN,
    }

    def process(self, event): 
        if event.type == pygame.QUIT:
            self.do_quit = True
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                #self.highscore = reset_highscore()
                reset_highscore()
                self.highscore = 0
            else:
                direction = self.KEY_TO_DIRECTION.get(event.key)
                if direction is not None:
                    self._step(direction)

    def _step(self, direction):
        new_head_pos = self.snake.new_head_pos(direction)
        if new_head_pos == self.snake.head_pos:
            return # wall in the way, snake does not move
        self.snake.direction = direction

        gem_collected = new_head_pos == self.gem.pos
        self.snake.move(new_head_pos, grow=gem_collected)

        if gem_collected:
            self._collect_gem()

        if self.snake.bites_itself():
            self.do_quit = True


    def _collect_gem(self):
        self.score += 1
        self.highscore = max(self.highscore, self.score)
        self.gem.respawn(self.snake.occupied_cells())

    #drawing

    @staticmethod
    def _to_pixel(pos):
        return pos[0] * STEP_SIZE, pos[1] * STEP_SIZE

    def _draw_text(self, msg, pos_xy):
        img = self.font.render(msg, True, (100, 100, 100))
        self.screen.blit(img, pos_xy)

    def draw(self):
        self.screen.fill((0, 100, 0))
        self._draw_text(f'highscore: {self.highscore}', (20, 20))
        self._draw_text (f'score: {self.score}', (20, 40))

        rotated_head = pygame.transform.rotate(self.head_img, self.snake.direction.angle)
        self.screen.blit(rotated_head, self._to_pixel(self.snake.head_pos))

        for segment in self.snake.tail:
            self.screen.blit(self.tail_img, self._to_pixel(segment))

        self.screen.blit(self.gem_img, self._to_pixel(self.gem.pos))

        pygame.display.flip()

    # main loop

    def run(self):
        while not self.do_quit:
            event = pygame.event.wait()
            self.process(event)
            self.draw()
        save_highscore(self.highscore)

def main():
    Game().run()

if __name__ == "__main__":
    main()




                       