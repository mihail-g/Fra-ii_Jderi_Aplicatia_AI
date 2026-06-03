import random
import math
import time

class SimulatedAnnealing:
    def __init__(self, distance_matrix, initial_temp=1000.0, cooling_rate=0.995, iterations=10000):
        self.dist_matrix = distance_matrix
        self.temp = initial_temp
        self.cooling_rate = cooling_rate
        self.iterations = iterations
        self.num_cities = len(distance_matrix)
        self.current_route = list(range(self.num_cities))
        random.shuffle(self.current_route)
        self.best_route = list(self.current_route)
        self.best_distance = self._calculate_distance(self.best_route)
        self.history = []

    def _calculate_distance(self, route):
        distance = 0
        for i in range(len(route)):
            distance += self.dist_matrix[route[i]][route[(i + 1) % len(route)]]
        return distance

    def _get_neighbor(self, route):
        neighbor = list(route)
        i, j = random.sample(range(self.num_cities), 2)
        neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
        return neighbor

    def run(self, callback=None):
        start_time = time.time()
        current_distance = self._calculate_distance(self.current_route)
        
        for i in range(self.iterations):
            neighbor = self._get_neighbor(self.current_route)
            neighbor_distance = self._calculate_distance(neighbor)
            
            # Acceptance probability
            if neighbor_distance < current_distance:
                self.current_route = neighbor
                current_distance = neighbor_distance
            else:
                prob = math.exp((current_distance - neighbor_distance) / self.temp)
                if random.random() < prob:
                    self.current_route = neighbor
                    current_distance = neighbor_distance
            
            # Update best
            if current_distance < self.best_distance:
                self.best_distance = current_distance
                self.best_route = list(self.current_route)
            
            elapsed = time.time() - start_time
            self.history.append((elapsed, self.best_distance))
            self.temp *= self.cooling_rate
            
            if callback and i % 100 == 0:
                callback(i, self.best_route, self.best_distance)
        
        execution_time = time.time() - start_time
        return self.best_route, self.best_distance, execution_time, self.history
