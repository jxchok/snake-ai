import pygame
from snake_env import SnakeEnv
from agent import Agent
import matplotlib.pyplot as plt

GAME_WIDTH = 750
HEIGHT = 800
UI_HEIGHT = 50
GAME_HEIGHT = HEIGHT - UI_HEIGHT
SPACE_SIZE = 50
BODY_PARTS = 3
SNAKE_COLOUR = "#00FF00"
FOOD_COLOUR = "#FF0000"
BACKGROUND_COLOUR = "#000000"
MAX_GAMES = 10000

class SnakeViewer:
    def __init__(self, env):
        pygame.init()
        self.env = env

        self.window = pygame.display.set_mode((GAME_WIDTH, HEIGHT))
        pygame.display.set_caption("Snake Ai Viewer")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 40)
        self.small_font = pygame.font.SysFont("consolas", 25)
    
    def render(self):

        snake, food_pos, score, game_over = self.env.get_render_data()

        self.window.fill(BACKGROUND_COLOUR)

        pygame.draw.rect(self.window, "#FFFFFF", (0, 0, GAME_WIDTH, UI_HEIGHT))

        score_text = self.font.render(f"Score: {score}", True, "#000000")
        score_rect = score_text.get_rect(center=(GAME_WIDTH // 2, UI_HEIGHT // 2))
        self.window.blit(score_text, score_rect)

        speed_text = self.small_font.render(f"Speed: {speed}", True, "#000000")
        self.window.blit(speed_text, (10, 10))

        


        
    
        pygame.draw.rect(self.window, FOOD_COLOUR, (food_pos[0], food_pos[1], SPACE_SIZE, SPACE_SIZE))
        pygame.draw.rect(self.window, "#000000", (food_pos[0], food_pos[1], SPACE_SIZE, SPACE_SIZE), 1)

        for x, y in snake:
            pygame.draw.rect(self.window, SNAKE_COLOUR, (x, y, SPACE_SIZE, SPACE_SIZE))
            pygame.draw.rect(self.window, "#000000", (x, y, SPACE_SIZE, SPACE_SIZE), 1)

        if game_over:
            text = self.font.render("GAME OVER", True, (255, 0, 0))
            rect = text.get_rect(center=(GAME_WIDTH // 2, HEIGHT // 2))
            self.window.blit(text, rect)

        pygame.display.update()

env = SnakeEnv()
agent = Agent()
viewer = SnakeViewer(env)
running = True

speed = 40

state_old = env.reset()
viewer.render()
scores = []
avg_100 = []
best_score = 0


while running:
    viewer.clock.tick(speed)
    
    if agent.n_games == MAX_GAMES:
        running = False
        break

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_UP:
            speed += 10

        elif event.key == pygame.K_DOWN:
            speed = max(10, speed - 10)


    action = agent.get_action(state_old)

    state_new, reward, done = env.step(action)

    agent.train_short_memory(state_old, action, reward, state_new, done)
    agent.remember(state_old, action, reward, state_new, done)
    
    state_old = state_new
    


    if done:
        agent.n_games += 1
        agent.train_long_memory()

        scores.append(env.score)

        if env.score > best_score:
            best_score = env.score
            # agent.model.save(f"snake_{best_score}.pth")

        avg = sum(scores[-100:]) / min(100, len(scores))
        avg_100.append(avg)
        

        print(
            f"Game {agent.n_games} | "
            f"Score={env.score} | "
            f"Best={best_score} | "
            f"Avg (100 games)={avg:.2f}"
        )

        state_old = env.reset()

    viewer.render()
    
    

pygame.quit()

games = range(1, len(scores) + 1)
plt.scatter(games, scores, s=2, label="Score")
plt.plot(games, avg_100, linewidth=2, label="Average (last 100 games)", color="#ff0000")

plt.xlabel("Game")
plt.ylabel("Score")
plt.title("Snake AI Training Progress")
plt.legend()

plt.show()