import random
import re

class MarkovChain:
    def __init__(self, order=2):
        self.order = order
        self.chain = {}

    def train(self, text):
        words = re.findall(r'\b\w+\b', text.lower())
        if len(words) < self.order:
            return

        for i in range(len(words) - self.order):
            state = tuple(words[i:i + self.order])
            next_word = words[i + self.order]
            if state not in self.chain:
                self.chain[state] = []
            self.chain[state].append(next_word)

    def generate(self, length=50, start_seed=None):
        if not self.chain:
            return "Chain not trained."

        if start_seed and tuple(start_seed.lower().split()[:self.order]) in self.chain:
            state = tuple(start_seed.lower().split()[:self.order])
        else:
            state = random.choice(list(self.chain.keys()))

        result = list(state)
        for _ in range(length):
            if state not in self.chain:
                break
            next_word = random.choice(self.chain[state])
            result.append(next_word)
            state = tuple(result[-self.order:])

        return " ".join(result)
