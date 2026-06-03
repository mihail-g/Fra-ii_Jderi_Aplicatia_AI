import random
import time

class GeneticAlgorithm:
    def __init__(self, distance_matrix, population_size=100, mutation_rate=0.01, generations=500):
        self.dist_matrix = distance_matrix
        self.pop_size = population_size
        self.mutation_rate = mutation_rate
        self.generations = generations
        self.num_cities = len(distance_matrix)
        self.population = self._init_population()
        self.best_route = None
        self.best_distance = float('inf')
        self.history = []

    def _init_population(self):
        population = []
        for _ in range(self.pop_size):
            route = list(range(self.num_cities))
            random.shuffle(route)
            population.append(route)
        return population

    def _calculate_distance(self, route):
        distance = 0
        for i in range(len(route)):
            distance += self.dist_matrix[route[i]][route[(i + 1) % len(route)]]
        return distance

    def _get_fitness(self, route):
        return 1 / self._calculate_distance(route)

    def _selection(self):
        fitness_scores = [self._get_fitness(route) for route in self.population]
        total_fitness = sum(fitness_scores)
        selection_probs = [f / total_fitness for f in fitness_scores]
        return random.choices(self.population, weights=selection_probs, k=2)

    def _crossover(self, parent1, parent2):
        start, end = sorted(random.sample(range(self.num_cities), 2))
        child = [None] * self.num_cities
        child[start:end] = parent1[start:end]
        
        p2_ptr = 0
        for i in range(self.num_cities):
            if child[i] is None:
                while parent2[p2_ptr] in child:
                    p2_ptr += 1
                child[i] = parent2[p2_ptr]
        return child

    def _mutate(self, route):
        if random.random() < self.mutation_rate:
            i, j = random.sample(range(self.num_cities), 2)
            route[i], route[j] = route[j], route[i]

    def run(self, callback=None):
        start_time = time.time()
        for gen in range(self.generations):
            new_population = []
            for _ in range(self.pop_size // 2):
                p1, p2 = self._selection()
                c1 = self._crossover(p1, p2)
                c2 = self._crossover(p2, p1)
                self._mutate(c1)
                self._mutate(c2)
                new_population.extend([c1, c2])
            
            self.population = new_population
            
            # Track best
            current_best = min(self.population, key=self._calculate_distance)
            current_dist = self._calculate_distance(current_best)
            
            if current_dist < self.best_distance:
                self.best_distance = current_dist
                self.best_route = current_best
            
            elapsed = time.time() - start_time
            self.history.append((elapsed, self.best_distance))
            
            if callback:
                callback(gen, self.best_route, self.best_distance)
        
        execution_time = time.time() - start_time
        return self.best_route, self.best_distance, execution_time, self.history
