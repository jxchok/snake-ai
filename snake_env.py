import random

GAME_WIDTH = 750
HEIGHT = 800
UI_HEIGHT = 50
GAME_HEIGHT = HEIGHT - UI_HEIGHT
SPEED = 10
SPACE_SIZE = 50
BODY_PARTS = 3
ACTIONS = ["straight", "left", "right"]
MAX_DISTANCE = max(GAME_WIDTH // SPACE_SIZE, GAME_HEIGHT // SPACE_SIZE)


class Snake:
    def __init__(self):
        self.coordinates = []
        self.direction_idx = 0
        self.directions = ["right", "down", "left", "up"]

        start_x = GAME_WIDTH // 2
        start_y = GAME_HEIGHT // 2 + UI_HEIGHT

        for i in range(BODY_PARTS):
            self.coordinates.append([start_x - SPACE_SIZE//2 ,start_y - SPACE_SIZE//2])

class Food:
    def __init__(self, snake):
        self.respawn(snake)
    
    def respawn(self, snake):
        while True:
            x = random.randint(0, (GAME_WIDTH // SPACE_SIZE) - 1) * SPACE_SIZE
            y = random.randint(0, (GAME_HEIGHT // SPACE_SIZE) - 1) * SPACE_SIZE + UI_HEIGHT

            if [x, y] not in snake.coordinates:
                self.coordinates = [x, y]
                break

class SnakeEnv:
    def __init__(self):
        self.snake = Snake()
        self.food = Food(self.snake)
        self.score = 0
        self.done = False
        self.frame_iteration = 0
        self.seen_states = {}


    def reset(self):
        self.snake = Snake()
        self.food = Food(self.snake)
        self.score = 0
        self.done = False
        self.frame_iteration = 0
        self.seen_states = {}
        return self.get_state_vector()
    
    def get_render_data(self):
        return self.snake.coordinates, self.food.coordinates, self.score, self.done

    def step(self, move):
        action = ACTIONS[move]
        if self.done:
            return self.get_state_vector(), 0, True
        


        new_head = self._get_next_head(action)
        self.frame_iteration += 1

        if self.is_collision(new_head):
            self.done = True
            return self.get_state_vector(), -10, True
        
        self.snake.coordinates.insert(0, new_head)

        if self.frame_iteration > 100 * len(self.snake.coordinates):
            self.done = True
            return self.get_state_vector(), -10, True
    

        reward = 0
        
        if new_head == self.food.coordinates:
            self.score += 1
            reward = 10
            self.food.respawn(self.snake)
            self.seen_states = {}
        else:
            self.snake.coordinates.pop()
            reward -= 0.01


        state_key = self._get_state_key()

        if state_key in self.seen_states:
            self.seen_states[state_key] += 1
            reward -= 2 * self.seen_states[state_key]
        else:
            self.seen_states[state_key] = 1

        head_x, head_y = new_head
        food_x, food_y = self.food.coordinates

        old_dist = abs(self.snake.coordinates[1][0] - food_x) + abs(self.snake.coordinates[1][1] - food_y)
        new_dist = abs(head_x - food_x) + abs(head_y - food_y)

        if new_dist < old_dist:
            reward += 0.1
        else:
            reward -+ 0.1

        return self.get_state_vector(), reward, self.done


    
    
    def _get_next_head(self, action):
        idx = self.snake.direction_idx

        if action == "left":
            idx = (idx - 1) % 4
        elif action == "right":
            idx = (idx + 1) % 4
        elif action == "straight":
            idx = idx

        self.snake.direction_idx = idx
        direction = self.snake.directions[idx]
        head_x, head_y = self.snake.coordinates[0]

        if direction == "right":
            head_x += SPACE_SIZE
        elif direction == "left":
            head_x -= SPACE_SIZE
        elif direction == "up":
            head_y -= SPACE_SIZE
        elif direction == "down":
            head_y += SPACE_SIZE

        return [head_x, head_y]
    
    def get_next_position(self, action): 
        head_x, head_y = self.snake.coordinates[0] 
        idx = self.snake.direction_idx 

        if action == "left": 
            idx = (idx - 1) % 4 
        elif action == "right": 
            idx = (idx + 1) % 4 
        
        direction = self.snake.directions[idx] 
        if direction == "right": 
            head_x += SPACE_SIZE 
        elif direction == "left": 
            head_x -= SPACE_SIZE
        elif direction == "up": 
            head_y -= SPACE_SIZE 
        elif direction == "down": 
            head_y += SPACE_SIZE 
            
        return [head_x, head_y]
    
    def is_collision(self, head):
        x, y = head

        if x < 0 or x >= GAME_WIDTH:
            return True
        if y < UI_HEIGHT or y >= HEIGHT:
            return True
        body = self.snake.coordinates[:-1]
        if head in body:
            return True

        return False
    

    def get_wall_distance(self, action):
        head_x, head_y = self.snake.coordinates[0]

        idx = self.snake.direction_idx

        if action == "left":
            idx = (idx - 1) % 4
        elif action == "right":
            idx = (idx + 1) % 4

        direction = self.snake.directions[idx]

        distance = 0

        while True:
            if direction == "right":
                head_x += SPACE_SIZE
            elif direction == "left":
                head_x -= SPACE_SIZE
            elif direction == "up":
                head_y -= SPACE_SIZE
            elif direction == "down":
                head_y += SPACE_SIZE

            if (head_x < 0 or head_x >= GAME_WIDTH or head_y < UI_HEIGHT or head_y >= HEIGHT):
                break

            distance += 1

        return distance
    
    def get_body_distance(self, action):
        head_x, head_y = self.snake.coordinates[0]

        idx = self.snake.direction_idx

        if action == "left":
            idx = (idx - 1) % 4
        elif action == "right":
            idx = (idx + 1) % 4

        direction = self.snake.directions[idx]

        distance = 0

        body = self.snake.coordinates[1:-1]

        while True:
            if direction == "right":
                head_x += SPACE_SIZE
            elif direction == "left":
                head_x -= SPACE_SIZE
            elif direction == "up":
                head_y -= SPACE_SIZE
            elif direction == "down":
                head_y += SPACE_SIZE

            distance += 1

            if [head_x, head_y] in body:
                return distance

            if (
                head_x < 0
                or head_x >= GAME_WIDTH
                or head_y < UI_HEIGHT
                or head_y >= HEIGHT
            ):
                return distance

    def _get_state_key(self):
        head = self.snake.coordinates[0]
        food = self.food.coordinates
        return (head[0], head[1], food[0], food[1], self.snake.direction_idx)

    
    def get_state_vector(self):
        head_x, head_y = self.snake.coordinates[0]
        food_x, food_y = self.food.coordinates

        danger_straight = int(
            self.is_collision(
                self.get_next_position("straight")
            )
        )

        danger_left = int(
            self.is_collision(
                self.get_next_position("left")
            )
        )

        danger_right = int(
            self.is_collision(
                self.get_next_position("right")
            )
        )

        food_left = int(food_x < head_x)
        food_right = int(food_x > head_x)
        food_up = int(food_y < head_y)
        food_down = int(food_y > head_y)

        moving_right = int(self.snake.direction_idx == 0)
        moving_down=  int(self.snake.direction_idx == 1)
        moving_left = int(self.snake.direction_idx == 2)
        moving_up = int(self.snake.direction_idx == 3)

        food_dx = (food_x - head_x) / GAME_WIDTH
        food_dy = (food_y - head_y) / GAME_HEIGHT

        wall_straight = self.get_wall_distance("straight") / MAX_DISTANCE
        wall_left = self.get_wall_distance("left") / MAX_DISTANCE
        wall_right = self.get_wall_distance("right") / MAX_DISTANCE

        body_straight = self.get_body_distance("straight") / MAX_DISTANCE
        body_left = self.get_body_distance("left") / MAX_DISTANCE
        body_right = self.get_body_distance("right") / MAX_DISTANCE


        return [
            danger_straight,
            danger_left,
            danger_right,

            food_left,
            food_right,
            food_up,
            food_down,

            moving_left,
            moving_right,
            moving_up,
            moving_down,

            food_dx,
            food_dy,

            wall_straight,
            wall_left,
            wall_right,

            body_straight,
            body_left,
            body_right
        ]



