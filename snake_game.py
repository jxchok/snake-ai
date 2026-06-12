import pygame
import random

GAME_WIDTH = 750
HEIGHT = 800
UI_HEIGHT = 50
GAME_HEIGHT = HEIGHT - UI_HEIGHT
SPEED = 10
SPACE_SIZE = 50
BODY_PARTS = 3
SNAKE_COLOUR = "#00FF00"
FOOD_COLOUR = "#FF0000"
BACKGROUND_COLOUR = "#000000"

class Snake:
    def __init__(self):
        self.coordinates = []
        self.direction = "right"

        start_x = GAME_WIDTH // 2
        start_y = GAME_HEIGHT // 2 + UI_HEIGHT

        for i in range(BODY_PARTS):
            self.coordinates.append([start_x - SPACE_SIZE//2 ,start_y - SPACE_SIZE//2])

    def draw(self, surface):
        for x, y in self.coordinates:
            pygame.draw.rect(surface, SNAKE_COLOUR, (x, y, SPACE_SIZE, SPACE_SIZE))
            pygame.draw.rect(surface, "#000000", (x, y, SPACE_SIZE, SPACE_SIZE), 1)

    def change_direction(self, new_dir):
        if new_dir == "left":
            if self.direction != "right":
                self.direction = new_dir
        elif new_dir == "right":
            if self.direction != "left":
                self.direction = new_dir
        elif new_dir == "up":
            if self.direction != "down":
                self.direction = new_dir
        elif new_dir == "down":
            if self.direction != "up":
                self.direction = new_dir


class Food:
    def __init__(self, snake):
        self.respawn(snake)
    
    def draw(self, surface):
        pygame.draw.rect(surface, FOOD_COLOUR, (self.coordinates[0], self.coordinates[1], SPACE_SIZE, SPACE_SIZE))
        pygame.draw.rect(surface, "#000000", (self.coordinates[0], self.coordinates[1], SPACE_SIZE, SPACE_SIZE),1)
    
    def respawn(self, snake):
        while True:
            x = random.randint(0, (GAME_WIDTH // SPACE_SIZE) - 1) * SPACE_SIZE
            y = random.randint(0, (GAME_HEIGHT // SPACE_SIZE) - 1) * SPACE_SIZE + UI_HEIGHT

            if [x, y] not in snake.coordinates:
                self.coordinates = [x, y]
                break


class SnakeGame:
    def __init__(self):
        self.snake = Snake()
        self.food = Food(self.snake)
        self.score = 0
        self.game_over = False

    def reset(self):
        self.__init__()

    def next_turn(self):

        head_x, head_y = self.snake.coordinates[0]

        if self.snake.direction == "up":
            head_y -= SPACE_SIZE
        elif self.snake.direction == "down":
            head_y += SPACE_SIZE
        elif self.snake.direction == "left":
            head_x -= SPACE_SIZE
        elif self.snake.direction == "right":
            head_x += SPACE_SIZE

        new_head = [head_x, head_y]

        if self.check_collisions_position(new_head):
            self.game_over = True
            print("Game Over")
            return
        
        self.snake.coordinates.insert(0, new_head)
        
        if new_head == self.food.coordinates:
            self.score += 1
            self.food.respawn(self.snake)
        else:
            self.snake.coordinates.pop()

    def check_collisions_position(self, head):
        x, y = head

        if x < 0 or x >= GAME_WIDTH:
            return True
        if y < UI_HEIGHT or y >= HEIGHT:
            return True

        body = self.snake.coordinates[:-1]
        if head in body:
            return True

        return False
    
    def draw(self, surface, font):
        surface.fill(BACKGROUND_COLOUR)

        pygame.draw.rect(surface, (255, 255, 255), (0,0, GAME_WIDTH, UI_HEIGHT))

        score_text = font.render(f"Score: {self.score}", True, (0,0,0))
        text_rect = score_text.get_rect(center=(GAME_WIDTH // 2, UI_HEIGHT // 2))
        surface.blit(score_text, text_rect)

        self.food.draw(surface)
        self.snake.draw(surface)

        if self.game_over:
            text = font.render("GAME OVER", True, (255, 0, 0))
            rect = text.get_rect(center=(GAME_WIDTH // 2, HEIGHT // 2))
            surface.blit(text, rect)

    





pygame.init()
window = pygame.display.set_mode((GAME_WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

clock = pygame.time.Clock()
running = True

font = pygame.font.SysFont("consolas", 40)

game = SnakeGame()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_w or event.key == pygame.K_UP:
                game.snake.change_direction("up")
            elif event.key == pygame.K_s or event.key == pygame.K_DOWN:
                game.snake.change_direction("down")
            elif event.key == pygame.K_a or event.key == pygame.K_LEFT:
                game.snake.change_direction("left")
            elif event.key == pygame.K_d or event.key == pygame.K_RIGHT:
                game.snake.change_direction("right")



    if not game.game_over:
        game.next_turn()


    game.draw(window, font)
    

    pygame.display.update()

    clock.tick(SPEED)

pygame.quit()



