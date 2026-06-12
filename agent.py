import torch
import random
from collections import deque
from model import Linear_QNet
from trainer import QTrainer


MAX_MEMORY = 100000
BATCH_SIZE = 100
LR = 0.001

class Agent:
    def __init__(self):
        self.n_games = 0
        self.epsilon = 0
        self.gamma = 0.9
        self.memory = deque(maxlen = MAX_MEMORY)

        self.model = Linear_QNet(19, 256, 3)
        self.trainer = QTrainer(self.model, lr = LR, gamma = self.gamma)

    def remember(self,state, action, reward, next_state, done):
        self.memory.append((state, action, reward, next_state, done))

    def train_long_memory(self):
        if len(self.memory) > BATCH_SIZE:
            mini_sample = random.sample(self.memory, BATCH_SIZE)
        else:
            mini_sample = self.memory

        states, actions, rewards, next_states, dones = zip(*mini_sample)

        self.trainer.train_step(states, actions, rewards, next_states, dones)

    def train_short_memory(self, state, action, reward, next_state, done):
        self.trainer.train_step(state, action, reward, next_state, done)


    def get_action(self, state):
        self.epsilon = max(5, 80 * (0.995 ** self.n_games))

        final_move = [0, 0, 0]

        if random.randint(0, 200) < self.epsilon:
            move = random.randint(0, 2)
        else:
            state0 = torch.tensor(state, dtype=torch.float)
            prediction = self.model(state0)
            move = torch.argmax(prediction).item()

        final_move[move] = 1
        return move
    



# peak at 45 at 400 game, close to 500 games got average 14, 570-80+ got average 15, close to 600 got average 16, 623 got 17, 636 got 18, 661 drop to 17, 700 getting close 16-17, 730 drop to 15 close to 16, close to 810 when to 16, 826 when to 17, game 1011 peak at 48,